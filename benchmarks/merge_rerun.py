#!/usr/bin/env python3
"""Replace one task family in a results file with a rerun of it.

    python3 benchmarks/merge_rerun.py base.jsonl rerun.jsonl out.jsonl

Used once: q03's wording was ambiguous ("for each state" when a vendor with no
invoices existed), one arm was marked wrong for a defensible LEFT JOIN three
times out of three, and the four SQL tasks were rerun against the corrected
wording. Dropping the old rows rather than keeping both stops a stale score
being averaged in with its own replacement.
"""
import json
import sys


def main(base_path, rerun_path, out_path):
    rerun = [json.loads(l) for l in open(rerun_path, encoding="utf-8")]
    replaced = {r["task_id"] for r in rerun}
    if not replaced:
        sys.exit("rerun file is empty")

    base = [json.loads(l) for l in open(base_path, encoding="utf-8")]
    kept = [r for r in base if r["task_id"] not in replaced]
    dropped = len(base) - len(kept)

    # Every arm/rep combination that existed before must exist after, or the
    # merge has quietly thinned the sample.
    before = {(r["arm"], r["task_id"], r["rep"]) for r in base
              if r["task_id"] in replaced}
    after = {(r["arm"], r["task_id"], r["rep"]) for r in rerun}
    missing = before - after
    if missing:
        sys.exit(f"rerun is missing {len(missing)} of the {len(before)} "
                 f"arm/task/rep cells it must replace, e.g. "
                 f"{sorted(missing)[:3]}")

    with open(out_path, "w", encoding="utf-8") as fh:
        for rec in kept + rerun:
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
    print(f"replaced {sorted(replaced)}: dropped {dropped}, added {len(rerun)}"
          f" -> {len(kept) + len(rerun)} records in {out_path}")


if __name__ == "__main__":
    main(*sys.argv[1:4])
