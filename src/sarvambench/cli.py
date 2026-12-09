"""Command line entry points.

    sarvambench estimate
    sarvambench run --repetitions 3 --cache-bust
    sarvambench report data/results.jsonl
"""
import argparse
import sys

from . import providers as P
from . import runner as R
from .report import build
from .tasks import build_tasks


def _select(names, allow_unverified):
    arms = dict(P.ALL_ARMS) if names else dict(P.TOKEN_FACTORY)
    if names:
        want = {n.strip() for n in names.split(",")}
        unknown = want - set(arms)
        if unknown:
            sys.exit(f"unknown arms: {', '.join(sorted(unknown))}")
        arms = {k: v for k, v in arms.items() if k in want}
    bad = [k for k, v in arms.items() if not v.get("prices_verified", False)]
    if bad and not allow_unverified:
        sys.exit(f"refusing to run {', '.join(bad)}: prices are UNVERIFIED. "
                 "Verify against the provider's own pricing page, update "
                 "providers.py, or pass --allow-unverified-prices to proceed "
                 "knowing the cost figures are not citable.")
    return arms


def main(argv=None):
    ap = argparse.ArgumentParser(prog="sarvambench")
    ap.add_argument("command", choices=["estimate", "run", "report", "selftest"])
    ap.add_argument("path", nargs="?", help="results file, for `report`")
    ap.add_argument("--arms", default="", help="comma-separated arm names")
    ap.add_argument("--task-ids", default="")
    ap.add_argument("--repetitions", type=int, default=3)
    ap.add_argument("--cache-bust", action="store_true",
                    help="unique entropy at position 0 so no arm inherits "
                         "another's prefix cache")
    ap.add_argument("--budget-usd", type=float, default=5.0)
    ap.add_argument("--allow-unverified-prices", action="store_true")
    ap.add_argument("--out", default="data/results.jsonl")
    ap.add_argument("--report-out", default="")
    ap.add_argument("--reference", default="s105b-noreason")
    args = ap.parse_args(argv)

    if args.command == "selftest":
        import subprocess
        return subprocess.call([sys.executable, "-m", "pytest", "-q", "tests"])

    if args.command == "report":
        if not args.path:
            sys.exit("report needs a results file")
        records, meta = R.read_jsonl(args.path)
        text = build(records, meta, args.reference)
        if args.report_out:
            with open(args.report_out, "w", encoding="utf-8") as fh:
                fh.write(text)
            print(f"wrote {args.report_out}")
        else:
            print(text)
        return 0

    R.load_env()
    arms = _select(args.arms, args.allow_unverified_prices)
    tasks = build_tasks()
    if args.task_ids:
        want = {t.strip() for t in args.task_ids.split(",")}
        tasks = [t for t in tasks if t["id"] in want]

    planned = len(tasks) * len(arms) * args.repetitions
    print(f"arms       : {', '.join(arms)}")
    print(f"tasks      : {len(tasks)} x {args.repetitions} reps x {len(arms)} arms "
          f"= {planned} requests")
    print(f"cache-bust : {args.cache_bust}")
    print(f"prices     : {P.PRICING_SOURCE} (read {P.PRICING_READ_ON})")

    rows = R.estimate(arms, tasks, args.repetitions)
    total_usd = sum(r["usd"] for r in rows)
    print("\nprojected worst-case spend, uncached, max_tokens fully used:")
    for r in rows:
        print(f"  {r['arm']:<22} {r['prompt_tokens']:>9,} prompt "
              f"{r['output_tokens']:>8,} out   INR {r['inr']:>8.2f}  USD {r['usd']:.4f}")
    print(f"  {'TOTAL':<22} {'':>9} {'':>8}        "
          f"INR {sum(r['inr'] for r in rows):>8.2f}  USD {total_usd:.4f} "
          f"(budget {args.budget_usd})")

    if total_usd > args.budget_usd:
        print(f"\nREFUSING TO RUN: projected ${total_usd:.2f} exceeds "
              f"--budget-usd {args.budget_usd}")
        return 2
    if args.command == "estimate":
        print("\nestimate only; no API calls made.")
        return 0

    missing = sorted({v["api_key_env"] for v in arms.values()
                      if not __import__("os").environ.get(v["api_key_env"])})
    if missing:
        print(f"\nMISSING KEYS: {', '.join(missing)}")
        return 1

    clients = {a: R.make_client(cfg) for a, cfg in arms.items()}
    print("\nwarming up (discarded)...")
    for a, cfg in arms.items():
        for _ in range(3):
            R.run_one(a, cfg, tasks[0], clients[a], args.cache_bust)

    meta = R.provenance()
    meta.update({"repetitions": args.repetitions, "cache_bust": args.cache_bust,
                 "arms": list(arms), "n_tasks": len(tasks),
                 "arm_order_per_rep": [R.arm_order(list(arms), r)
                                       for r in range(args.repetitions)]})

    records = []
    for rep in range(args.repetitions):
        for a in R.arm_order(list(arms), rep):      # Latin square
            print(f"  rep {rep + 1}/{args.repetitions}  {a}")
            for t in tasks:
                records.append(R.run_one(a, arms[a], t, clients[a],
                                         args.cache_bust))

    R.write_jsonl(args.out, records, meta)
    print(f"\nwrote {args.out} ({len(records)} records)")
    print(build(records, meta, args.reference))
    return 0


if __name__ == "__main__":
    sys.exit(main())
