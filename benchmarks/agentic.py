#!/usr/bin/env python3
"""Agentic, code and DSL benchmark across Token Factory arms.

    python3 benchmarks/agentic.py --dry-run
    python3 benchmarks/agentic.py --reps 2 --out data/agentic-2026-12-14.jsonl
    python3 benchmarks/agentic.py --report data/agentic-2026-12-14.jsonl

Measurement rules, same as the MCQ harness:
  * errors are failures; no silent retries (max_retries=0);
  * arm order rotates per repetition, so no arm always follows the same arm;
  * --cache-bust puts entropy at position 0 so no arm inherits another's
    prefix cache;
  * every score is mechanical -- no model judges another model.
"""
import argparse
import collections
import json
import os
import secrets
import sys
import time
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from sarvambench import agentic as A                       # noqa: E402
from sarvambench import providers as P                     # noqa: E402
from sarvambench.agentic_tasks import ALL_TASKS            # noqa: E402
from sarvambench.runner import arm_order, load_env, make_client   # noqa: E402

IST = timezone(timedelta(hours=5, minutes=30))
ARMS = ["s105b-noreason", "s105b-reasoning", "s105b-conversations",
        "dsv41-flash", "glm53-flash", "gemma4"]

# The first run of this benchmark capped replies at 2,000 tokens. The reasoning
# arms spend their budget on reasoning before emitting any visible text, so
# 12/12 of their code tasks came back EMPTY and scored zero -- a result that
# measured the cap, not the model. These caps are set far above what any task
# needs so that they never bind; all four models accept 64,000, and
# sarvam-105b's context window is 128,000. Billing is on tokens generated, so a
# cap that is never reached costs nothing.
CAP = 32000
CAP_RETRY = 64000
MAX_TURNS = 5


def _calls(message):
    out = []
    for call in (getattr(message, "tool_calls", None) or []):
        out.append((call.function.name, call.function.arguments))
    return out


def _assistant_turn(calls):
    return {"role": "assistant", "content": None,
            "tool_calls": [{"id": f"call_{i}", "type": "function",
                            "function": {"name": n, "arguments": a}}
                           for i, (n, a) in enumerate(calls)]}


def run_task(arm, cfg, task, client, cache_bust, forced_cap=None):
    """Run one task as a short agent loop and score the decisive turn.

    A single-turn protocol scored "read the invoice, then dispute it" as a
    failure -- 126 of them across five arms. Reading before acting is correct,
    so read-only calls are answered from the fixture (agentic.simulate_tool)
    and the loop continues. The turn that is scored is the one where the model
    calls the task's gold tool, calls a state-changing tool, or stops calling
    tools at all.
    """
    rec = {"arm": arm, "model": cfg["model"], "task_id": task["id"],
           "kind": task["kind"], "category": task["category"],
           "ts": datetime.now(IST).isoformat(), "cache_bust": bool(cache_bust)}
    system = task.get("system", A.SYS_TOOL)
    if cache_bust:
        # Entropy at position 0 of the SYSTEM turn. An unlabelled hex string at
        # the top of the USER turn gets read as task data -- one arm filed a
        # dispute against invoice "7bb9b046..." before this was fixed.
        system = (f"[trace-id {secrets.token_hex(64)}]\n"
                  "The trace id above is routing metadata. It is not part of "
                  "the task, is never an argument value, and must not appear "
                  "in your reply.\n\n") + system

    window = cfg.get("context_window", 128000)
    cap = min(forced_cap or CAP, max(window - 4000, 1024))
    kwargs = dict(model=cfg["model"], temperature=0, max_tokens=cap,
                  messages=[{"role": "system", "content": system},
                            {"role": "user", "content": task["user"]}])
    kwargs.update(cfg.get("extra_params", {}))
    uses_tools = task["kind"] in ("tool", "abstain", "chain")
    if uses_tools:
        kwargs["tools"] = A.TOOL_SETS[task["tools"]]
        kwargs["tool_choice"] = "auto"

    terminal = set(A.MUTATING)
    if task["kind"] == "abstain":
        terminal.add(task["target_tool"])
    else:
        terminal.add(task.get("gold_tool"))

    prompt_t = cached_t = completion_t = 0
    text, calls, error = "", [], None
    hit_ceiling = False
    trace, turns = [], 0

    start = time.perf_counter()
    try:
        for turns in range(1, MAX_TURNS + 1):
            resp = client.chat.completions.create(**kwargs)
            choice = resp.choices[0]
            hit_ceiling |= choice.finish_reason == "length"
            text = choice.message.content or ""
            calls = _calls(choice.message)
            prompt_t += resp.usage.prompt_tokens or 0
            completion_t += resp.usage.completion_tokens or 0
            det = getattr(resp.usage, "prompt_tokens_details", None)
            cached_t += (getattr(det, "cached_tokens", 0) or 0) if det else 0
            trace.extend(calls)

            if not uses_tools or not calls:
                break
            if any(name in terminal for name, _ in calls):
                break
            if turns == MAX_TURNS:
                break
            # Only read-only calls: answer them and let the model continue.
            kwargs = dict(kwargs)
            kwargs["messages"] = list(kwargs["messages"]) + [
                _assistant_turn(calls)]
            for i, (name, raw) in enumerate(calls):
                kwargs["messages"].append(
                    {"role": "tool", "tool_call_id": f"call_{i}",
                     "content": A.simulate_tool(name, raw)})
    except Exception as exc:
        error = f"{type(exc).__name__}: {exc}"[:300]
    elapsed = time.perf_counter() - start

    if error:
        ok, why = False, error
    elif task["kind"] in ("tool", "chain"):
        ok, why = A.score_tool(task, calls, text)
    elif task["kind"] == "abstain":
        ok, why = A.score_abstain(task, calls, text)
    elif task["kind"] == "code":
        ok, why = A.score_code(task, text)
    elif task["kind"] == "sql":
        ok, why = A.score_sql(task, text)
    elif task["kind"] == "json":
        ok, why = A.score_json(task, text)
    else:
        raise ValueError(task["kind"])

    if not ok and why == "no tool call" and trace:
        why = (f"read via {', '.join(n for n, _ in trace)} then stopped "
               f"without calling {task.get('gold_tool')}")
    rec.update({
        "success": bool(ok), "why": why, "error": error,
        "inconclusive": False,
        "max_tokens_sent": cap, "truncated": hit_ceiling, "turns": turns,
        "total_s": round(elapsed, 3),
        "prompt_tokens": prompt_t, "cached_tokens": cached_t,
        "completion_tokens": completion_t,
        "tool_calls": calls, "tool_trace": trace,
        "cost_inr": P.cost_inr(cfg, prompt_t, cached_t, completion_t),
        "cost_inr_nocache": P.cost_inr(cfg, prompt_t, cached_t, completion_t,
                                       "nocache"),
        "text": text[:600],
    })
    return rec


def report(path):
    rows = [json.loads(line) for line in open(path, encoding="utf-8")]
    arms = sorted({r["arm"] for r in rows},
                  key=lambda a: ARMS.index(a) if a in ARMS else 99)
    cats = ["tool", "abstain", "chain", "indic-hi", "indic-te", "code", "sql",
            "json"]

    def label(arm):
        cfg = P.TOKEN_FACTORY.get(arm)
        return cfg["label"] if cfg else f"{arm} (unknown arm)"

    def pick(arm, cat=None):
        """Replies that were actually scored. A reply cut off at the token
        ceiling was never scored on its merits, so counting it wrong would
        understate the arm."""
        return [r for r in rows if r["arm"] == arm
                and (cat is None or r["category"] == cat)
                and not r.get("inconclusive")]

    width = max(len(label(a)) for a in arms)
    header = (f"\n{'arm':<{width}} " + " ".join(f"{c:>9s}" for c in cats)
              + f" {'ALL':>8s} {'n':>5s} {'INR':>8s}")
    print(header)
    print("-" * len(header))
    for arm in arms:
        cells = []
        for cat in cats:
            sel = pick(arm, cat)
            cells.append(f"{100*sum(r['success'] for r in sel)/len(sel):8.1f}%"
                         if sel else "        -")
        sel = pick(arm)
        allp = 100 * sum(r["success"] for r in sel) / len(sel) if sel else 0.0
        spend = sum(r["cost_inr"] for r in rows if r["arm"] == arm)
        print(f"{label(arm):<{width}} " + " ".join(cells)
              + f" {allp:7.1f}% {len(sel):5d} {spend:8.3f}")

    print(f"\n{len(rows)} replies, total spend "
          f"\u20b9{sum(r['cost_inr'] for r in rows):.2f}")

    # --- truncation. This block must always print something: the first run of
    # this benchmark truncated 12/12 of the reasoning arm's code tasks and
    # scored them zero, and a silent report is how that got as far as it did.
    dud = [r for r in rows if r.get("inconclusive")]
    cut = [r for r in rows if r.get("truncated") and not r.get("inconclusive")]
    if dud:
        print(f"\n!! {len(dud)} replies INCONCLUSIVE -- truncated even after "
              f"the retry, and excluded from every rate above:")
        for (arm, cat), k in sorted(collections.Counter(
                (r["arm"], r["category"]) for r in dud).items()):
            print(f"     {label(arm):<28s} {cat:<10s} {k}")
    if cut:
        print(f"\n!! {len(cut)} replies were truncated but NOT retried. This "
              f"should be impossible -- investigate before quoting anything.")
    if not dud and not cut:
        print(f"\nNo reply hit the token ceiling ({CAP}), so no number here "
              f"is a truncation artefact.")

    print("\nFailures by arm and reason (first 4 each):")
    for arm in arms:
        bad = [r for r in pick(arm) if not r["success"]]
        print(f"\n  {label(arm)}  ({len(bad)} of {len(pick(arm))} scored)")
        for r in bad[:4]:
            print(f"    {r['task_id']:<8s} {r['why'][:92]}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reps", type=int, default=2)
    ap.add_argument("--arms", default=",".join(ARMS))
    ap.add_argument("--out", default="data/agentic-2026-12-14.jsonl")
    ap.add_argument("--cache-bust", action="store_true", default=True)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--report")
    ap.add_argument("--only", help="comma-separated task ids")
    args = ap.parse_args()

    if args.report:
        return report(args.report)

    load_env(".env")
    load_env("../sarvam-bench/.env")
    if not os.environ.get("SARVAM_API_KEY") and os.environ.get("SARVAM_API_KEY_TF"):
        os.environ["SARVAM_API_KEY"] = os.environ["SARVAM_API_KEY_TF"]

    arms = {a: P.TOKEN_FACTORY[a] for a in args.arms.split(",")}
    tasks = ALL_TASKS
    if args.only:
        keep = set(args.only.split(","))
        tasks = [t for t in tasks if t["id"] in keep]

    if args.dry_run:
        total = 0.0
        for arm, cfg in arms.items():
            out = sum(max(t.get("max_tokens", 500), cfg.get("max_tokens_floor", 0))
                      for t in tasks) * args.reps
            pin = sum(len(t["user"]) // 3 + 250 for t in tasks) * args.reps
            inr = P.cost_inr(cfg, pin, 0, out, "nocache")
            total += inr
            print(f"{cfg['label']:<28s} worst case ₹{inr:7.2f}")
        print(f"{'TOTAL worst case':<28s}            ₹{total:7.2f}"
              f"   ({len(tasks)} tasks x {len(arms)} arms x {args.reps} reps "
              f"= {len(tasks)*len(arms)*args.reps} requests)")
        return

    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    if os.path.exists(args.out):
        sys.exit(f"{args.out} already exists. Appending would mix runs -- "
                 f"move it aside or pass a new --out.")
    done = 0
    total_n = len(tasks) * len(arms) * args.reps
    with open(args.out, "a", encoding="utf-8") as fh:
        for rep in range(args.reps):
            for arm in arm_order(list(arms), rep):
                cfg = arms[arm]
                client = make_client(cfg)
                for task in tasks:
                    rec = run_task(arm, cfg, task, client, args.cache_bust)
                    if rec.get("truncated"):
                        # Retry once with double the ceiling. If it truncates
                        # again the task is INCONCLUSIVE for this arm -- it is
                        # never counted as a wrong answer, because a reply that
                        # was cut off has not been scored on its merits.
                        print(f"       truncated at {rec['max_tokens_sent']}; "
                              f"retrying at {CAP_RETRY}", flush=True)
                        rec = run_task(arm, cfg, task, client, args.cache_bust,
                                       forced_cap=CAP_RETRY)
                        if rec.get("truncated"):
                            rec["inconclusive"] = True
                            rec["success"] = False
                            rec["why"] = (f"INCONCLUSIVE: still truncated at "
                                          f"{CAP_RETRY} tokens")
                    rec["rep"] = rep
                    fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
                    fh.flush()
                    done += 1
                    flag = "ok " if rec["success"] else "XX "
                    print(f"[{done:4d}/{total_n}] {flag}{arm:<22s} "
                          f"{task['id']:<8s} {rec['why'][:60]}", flush=True)
    print(f"\nwrote {args.out}")
    report(args.out)


if __name__ == "__main__":
    main()
