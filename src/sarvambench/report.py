"""Build the results tables from a results file. Nothing is typed by hand."""
from collections import defaultdict

from . import providers as P
from . import stats as S
from .tasks import CATEGORIES, CATEGORY_TITLES, CONTESTABLE_TASKS

COST_FIELDS = [("cost_inr", "as billed"),
               ("cost_inr_nocache", "no cache"),
               ("cost_inr_fullcache", "full cache")]


def _block(rs, cost_field="cost_inr"):
    successes = [r for r in rs if r["success"]]
    spend = sum(r.get(cost_field) or 0 for r in rs)
    return {
        "n": len(rs),
        "ttft50": S.percentile([r["ttft_visible_s"] for r in rs], 0.50),
        "ttft95": S.percentile([r["ttft_visible_s"] for r in rs], 0.95),
        "out50": S.percentile([r.get("completion_tokens") for r in rs], 0.50),
        "reas50": S.percentile([r.get("reasoning_chars") for r in rs], 0.50),
        "cached": S.percentile([r.get("cached_share") for r in rs], 0.50),
        "succ": round(len(successes) / len(rs), 3) if rs else None,
        "per_succ": round(spend / len(successes), 5) if successes else None,
    }


def _table(groups, head):
    lines = [
        f"\n| {head} | n | TTFT p50 | TTFT p95 | out tok p50 | reasoning ch p50 "
        "| cached share | Success | INR/success |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for name, rs in groups:
        b = _block(rs)
        lines.append(
            f"| {name} | {b['n']} | {b['ttft50']} | {b['ttft95']} | {b['out50']} "
            f"| {b['reas50']} | {b['cached']} | {b['succ']} | {b['per_succ']} |")
    return "\n".join(lines)


def build(records, meta=None, reference="s105b-noreason"):
    out = []
    arms = sorted({r["arm"] for r in records})
    voted, arms_v, tasks = S.majority_vote(records)

    out.append("# Results\n")
    if meta:
        out.append(f"Run started {meta.get('started_at')} · commit "
                   f"`{(meta.get('git_commit') or 'n/a')[:8]}`"
                   f"{' (dirty tree)' if meta.get('git_dirty') else ''} · "
                   f"plan SHA-256 `{(meta.get('analysis_plan_sha256') or 'n/a')[:12]}` · "
                   f"FX INR {meta.get('fx_inr_per_usd')}/USD · prices read "
                   f"{meta.get('pricing_read_on')}\n")
    spend = sum(r.get("cost_inr") or 0 for r in records)
    out.append(f"{len(records)} requests · total spend INR {spend:.2f} "
               f"(USD {spend / P.FX_INR_PER_USD:.3f})\n")

    out.append(_table([(P.label(a), [r for r in records if r["arm"] == a])
                       for a in arms], "Arm"))

    for cat in CATEGORIES:
        sub = [r for r in records if r["category"] == cat]
        if sub:
            out.append(f"\n**{CATEGORY_TITLES[cat]}**")
            out.append(_table([(P.label(a), [r for r in sub if r["arm"] == a])
                               for a in arms], "Arm"))

    # ---- accuracy at the task level, with intervals
    out.append("\n## Accuracy (task level, n = %d independent tasks)\n" % len(tasks))
    out.append("| Arm | tasks passed | Wilson 95% CI |")
    out.append("|---|---:|---:|")
    for a in arms:
        k = sum(voted[a].values())
        lo, hi = S.wilson(k, len(tasks))
        out.append(f"| {P.label(a)} | {k}/{len(tasks)} | "
                   f"{lo * 100:.1f}% – {hi * 100:.1f}% |")

    if reference in arms:
        out.append(f"\n### Exact McNemar against {P.label(reference)}\n")
        out.append("| Arm | discordant (ref only / arm only) | p |")
        out.append("|---|---:|---:|")
        raw = []
        for a in arms:
            if a == reference:
                continue
            ro, ao, p = S.mcnemar_exact(voted, reference, a, tasks)
            raw.append((a, ro, ao, p))
        adj = S.holm_bonferroni([r[3] for r in raw])
        for (a, ro, ao, p), q in zip(raw, adj):
            out.append(f"| {P.label(a)} | {ro} / {ao} | {p:.3f} (Holm {q:.3f}) |")

        # ---- latency
        out.append(f"\n## Latency: Wilcoxon signed-rank on paired per-task median TTFT\n")
        out.append(f"Reference {P.label(reference)}. Negative Hodges-Lehmann "
                   "means the reference is faster.\n")
        out.append("| Arm | n | z | p | HL median difference |")
        out.append("|---|---:|---:|---:|---:|")
        for a in arms:
            if a == reference:
                continue
            d = S.paired_median_ttft(records, reference, a, tasks)
            n, z, p, hl = S.wilcoxon_signed_rank(d)
            out.append(f"| {P.label(a)} | {n} | {z:+.2f} | {p:.2e} | {hl * 1000:+.0f} ms |")

        # ---- cost, all three cache assumptions
        out.append("\n## Cost per successful task, relative to "
                   f"{P.label(reference)}\n")
        out.append("Total spend including failures, divided by successes. "
                   "Bootstrap over tasks, 10,000 resamples. The three columns "
                   "apply one cache assumption to every arm; a real workload "
                   "lies between the last two, set by its hit rate.\n")
        header = "| Arm | " + " | ".join(lbl for _, lbl in COST_FIELDS) + " |"
        out.append(header)
        out.append("|---|" + "---:|" * len(COST_FIELDS))
        for a in arms:
            if a == reference:
                continue
            cells = []
            for field, _ in COST_FIELDS:
                pt, lo, hi = S.bootstrap_cost_ratio(records, a, reference,
                                                    tasks, field)
                cells.append(f"{pt:.2f}x [{lo:.2f}, {hi:.2f}]")
            out.append(f"| {P.label(a)} | " + " | ".join(cells) + " |")

    # ---- cache share, which explains most cost differences
    out.append("\n## Cached-token share\n")
    out.append("| Arm | cached / prompt tokens |")
    out.append("|---|---:|")
    for a in arms:
        share = S.cached_share(records, a)
        out.append(f"| {P.label(a)} | {share:.3f} |" if share is not None
                   else f"| {P.label(a)} | n/a |")

    stable, total = S.determinism(records)
    out.append(f"\n## Determinism\n\n{stable} of {total} (arm, task) cells had "
               f"all repetitions agree ({stable / total * 100:.1f}%).\n")

    failures = [r for r in records if not r["success"]]
    if failures:
        out.append(f"## Failures: {len(failures)} of {len(records)}\n")
        grouped = defaultdict(list)
        for r in failures:
            grouped[(r["arm"], r["task_id"])].append(r)
        for (arm, task_id), rs in sorted(grouped.items()):
            note = " **[label contestable]**" if task_id in CONTESTABLE_TASKS else ""
            detail = rs[0]["error"] or f"wrong answer: {rs[0]['text'][:70]!r}"
            out.append(f"- {P.label(arm)} / {task_id} ({len(rs)}x){note}: {detail}")
    else:
        out.append("No failures.\n")
    return "\n".join(out) + "\n"
