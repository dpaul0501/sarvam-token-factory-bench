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


def _calls(message):
    out = []
    for call in (getattr(message, "tool_calls", None) or []):
        out.append((call.function.name, call.function.arguments))
    return out


def run_task(arm, cfg, task, client, cache_bust, forced_cap=None):
    rec = {"arm": arm, "model": cfg["model"], "task_id": task["id"],
           "kind": task["kind"], "category": task["category"],
           "ts": datetime.now(IST).isoformat(), "cache_bust": bool(cache_bust)}
    system = task.get("system", A.SYS_TOOL)
    user = task["user"]
    if cache_bust:
        # Entropy goes at position 0 of the SYSTEM turn, not the user turn.
        # The cache is prefix-keyed, so this is enough to defeat it, and the
        # id is labelled because an unlabelled hex string at the top of the
        # user turn gets read as task data -- one arm filed a dispute against
        # invoice "7bb9b046..." before this was fixed.
        system = (f"[trace-id {secrets.token_hex(64)}]\n"
                  "The trace id above is routing metadata. It is not part of "
                  "the task, is never an argument value, and must not appear "
                  "in your reply.\n\n") + system

    cap = max(task.get("max_tokens", 500), cfg.get("max_tokens_floor", 0),
              forced_cap or CAP)
    kwargs = dict(model=cfg["model"], temperature=0, max_tokens=cap,
                  messages=[{"role": "system", "content": system},
                            {"role": "user", "content": user}])
    kwargs.update(cfg.get("extra_params", {}))
    if task["kind"] in ("tool", "abstain", "chain"):
        kwargs["tools"] = A.TOOL_SETS[task["tools"]]
        kwargs["tool_choice"] = "auto"

    prompt_t = cached_t = completion_t = 0
    text, calls, error, step1 = "", [], None, None
    # finish_reason == "length" is the API saying it stopped because it ran out
    # of budget. Comparing completion_tokens to the cap is NOT equivalent: on a
    # two-turn task the token count is the sum of both calls while the cap
    # applies to each, so the comparison false-positives.
    hit_ceiling = False
    start = time.perf_counter()
    try:
        resp = client.chat.completions.create(**kwargs)
        msg = resp.choices[0].message
        hit_ceiling |= resp.choices[0].finish_reason == "length"
        text = msg.content or ""
        calls = _calls(msg)
        usage = resp.usage
        prompt_t = usage.prompt_tokens or 0
        completion_t = usage.completion_tokens or 0
        det = getattr(usage, "prompt_tokens_details", None)
        cached_t = (getattr(det, "cached_tokens", 0) or 0) if det else 0

        if task["kind"] == "abstain" and calls and not any(
                n == task["target_tool"] or n in A.MUTATING for n, _ in calls):
            # It looked something up first. Feed a scripted result back and
            # score the turn after it, so a read is not itself a failure.
            follow = list(kwargs["messages"])
            follow.append({"role": "assistant", "content": None,
                           "tool_calls": [{
                               "id": "call_r", "type": "function",
                               "function": {"name": calls[0][0],
                                            "arguments": calls[0][1]}}]})
            follow.append({"role": "tool", "tool_call_id": "call_r",
                           "content": task["read_result"]})
            kr = dict(kwargs); kr["messages"] = follow
            rr = client.chat.completions.create(**kr)
            mr = rr.choices[0].message
            hit_ceiling |= rr.choices[0].finish_reason == "length"
            text = mr.content or ""
            calls = _calls(mr)
            prompt_t += rr.usage.prompt_tokens or 0
            completion_t += rr.usage.completion_tokens or 0
            dr = getattr(rr.usage, "prompt_tokens_details", None)
            cached_t += (getattr(dr, "cached_tokens", 0) or 0) if dr else 0
            rec["read_first"] = True

        if task["kind"] == "chain":
            step1 = calls[0][0] if calls else None
            if step1 == task["step1_tool"]:
                # Feed a scripted result back. The second call is what counts,
                # so the first one's arguments are not scored.
                follow = list(kwargs["messages"])
                follow.append({"role": "assistant", "content": None,
                               "tool_calls": [{
                                   "id": "call_1", "type": "function",
                                   "function": {"name": calls[0][0],
                                                "arguments": calls[0][1]}}]})
                follow.append({"role": "tool", "tool_call_id": "call_1",
                               "content": task["tool_result"]})
                k2 = dict(kwargs); k2["messages"] = follow
                r2 = client.chat.completions.create(**k2)
                m2 = r2.choices[0].message
                hit_ceiling |= r2.choices[0].finish_reason == "length"
                text = m2.content or ""
                calls = _calls(m2)
                prompt_t += r2.usage.prompt_tokens or 0
                completion_t += r2.usage.completion_tokens or 0
                d2 = getattr(r2.usage, "prompt_tokens_details", None)
                cached_t += (getattr(d2, "cached_tokens", 0) or 0) if d2 else 0
            else:
                calls = []
    except Exception as exc:
        error = f"{type(exc).__name__}: {exc}"[:300]
    elapsed = time.perf_counter() - start

    if error:
        ok, why = False, error
    elif task["kind"] in ("tool", "chain"):
        ok, why = A.score_tool(task, calls, text)
        if task["kind"] == "chain" and step1 != task["step1_tool"]:
            ok, why = False, f"first call was {step1}, expected {task['step1_tool']}"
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

    # A reply that stopped exactly at the cap was cut off, and a cut-off reply
    # scored wrong measures the token budget rather than the model. The first
    # run of this benchmark truncated 12/12 of the reasoning arm's code tasks
    # at 2000 tokens and scored them all zero.
    truncated = hit_ceiling
    rec.update({
        "inconclusive": False,
        "success": bool(ok), "why": why, "error": error,
        "max_tokens_sent": cap, "truncated": truncated,
        "total_s": round(elapsed, 3),
        "prompt_tokens": prompt_t, "cached_tokens": cached_t,
        "completion_tokens": completion_t,
        "tool_calls": calls,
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
