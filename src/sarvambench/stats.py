"""The statistics named in ANALYSIS-PLAN.md. Standard library only.

The independent unit is the TASK, not the request. Repetitions measure
determinism, not sample size: reporting n = requests would treat three samples
of one item as three items and overstate precision by sqrt(reps).
"""
import math
import random
from collections import defaultdict


def wilson(successes, n, z=1.96):
    """Wilson score interval. Correct at p = 0 and p = 1, unlike the normal
    approximation, which has zero width there."""
    if n == 0:
        return (0.0, 0.0)
    p = successes / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = (z / denom) * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (max(0.0, centre - half), min(1.0, centre + half))


def majority_vote(records, arms=None, tasks=None):
    """Per (arm, task): passed if a majority of repetitions passed."""
    cells = defaultdict(list)
    for r in records:
        cells[(r["arm"], r["task_id"])].append(bool(r["success"]))
    arms = arms or sorted({a for a, _ in cells})
    tasks = tasks or sorted({t for _, t in cells})
    out = {}
    for arm in arms:
        out[arm] = {}
        for task in tasks:
            reps = cells.get((arm, task), [])
            out[arm][task] = bool(reps) and sum(reps) * 2 > len(reps)
    return out, arms, tasks


def determinism(records):
    """Fraction of (arm, task) cells whose repetitions all agree."""
    cells = defaultdict(list)
    for r in records:
        cells[(r["arm"], r["task_id"])].append(bool(r["success"]))
    total = len(cells)
    stable = sum(1 for reps in cells.values() if len(set(reps)) <= 1)
    return stable, total


def mcnemar_exact(voted, a, b, tasks):
    """Exact two-sided McNemar on paired task outcomes.

    Returns (a_only, b_only, p). The binomial test on discordant pairs is the
    right test here because every arm sees every task.
    """
    a_only = sum(1 for t in tasks if voted[a][t] and not voted[b][t])
    b_only = sum(1 for t in tasks if voted[b][t] and not voted[a][t])
    n = a_only + b_only
    if n == 0:
        return a_only, b_only, 1.0
    lo = min(a_only, b_only)
    p = 2 * sum(math.comb(n, i) for i in range(lo + 1)) / (2 ** n)
    return a_only, b_only, min(1.0, p)


def _normal_sf(z):
    return 0.5 * math.erfc(abs(z) / math.sqrt(2))


def wilcoxon_signed_rank(paired_diffs):
    """Normal-approximation Wilcoxon with a Hodges-Lehmann effect size.

    Returns (n_nonzero, z, two_sided_p, hodges_lehmann_median).
    Latency distributions are right-skewed, so medians and a rank test rather
    than means and a t-test.
    """
    diffs = [d for d in paired_diffs if d != 0]
    n = len(diffs)
    if n < 1:
        return 0, 0.0, 1.0, 0.0
    order = sorted(range(n), key=lambda i: abs(diffs[i]))
    w_plus = sum(rank + 1 for rank, i in enumerate(order) if diffs[i] > 0)
    mu = n * (n + 1) / 4
    sigma = math.sqrt(n * (n + 1) * (2 * n + 1) / 24)
    z = (w_plus - mu) / sigma if sigma else 0.0
    walsh = sorted((diffs[i] + diffs[j]) / 2
                   for i in range(n) for j in range(i, n))
    return n, z, 2 * _normal_sf(z), walsh[len(walsh) // 2]


def paired_median_ttft(records, a, b, tasks):
    """Per-task median TTFT for arm a minus arm b."""
    per = defaultdict(lambda: defaultdict(list))
    for r in records:
        if r["ttft_visible_s"] is not None:
            per[r["arm"]][r["task_id"]].append(r["ttft_visible_s"])

    def med(arm, task):
        xs = sorted(per[arm][task])
        return xs[len(xs) // 2] if xs else None

    out = []
    for t in tasks:
        x, y = med(a, t), med(b, t)
        if x is not None and y is not None:
            out.append(x - y)
    return out


def bootstrap_cost_ratio(records, a, b, tasks, cost_field="cost_inr",
                         resamples=10000, seed=13):
    """Bootstrap CI for (cost per success of a) / (cost per success of b).

    Whole TASKS are resampled, and cost-per-success is recomputed inside each
    resample, because cost per success is a ratio of two random quantities and
    its interval cannot be propagated analytically.
    """
    cost = defaultdict(lambda: defaultdict(float))
    succ = defaultdict(lambda: defaultdict(int))
    for r in records:
        cost[r["arm"]][r["task_id"]] += r.get(cost_field) or 0.0
        succ[r["arm"]][r["task_id"]] += bool(r["success"])

    def cps(arm, task_sample):
        c = sum(cost[arm][t] for t in task_sample)
        s = sum(succ[arm][t] for t in task_sample)
        return (c / s) if s else float("nan")

    point = cps(a, tasks) / cps(b, tasks)
    rng = random.Random(seed)
    ratios = []
    for _ in range(resamples):
        sample = [rng.choice(tasks) for _ in tasks]
        denom = cps(b, sample)
        if denom and not math.isnan(denom):
            ratios.append(cps(a, sample) / denom)
    ratios.sort()
    lo = ratios[int(0.025 * len(ratios))]
    hi = ratios[int(0.975 * len(ratios))]
    return point, lo, hi


def holm_bonferroni(pvalues):
    """Holm-Bonferroni adjusted p-values, order preserved."""
    indexed = sorted(enumerate(pvalues), key=lambda kv: kv[1])
    m = len(pvalues)
    adjusted = [0.0] * m
    running = 0.0
    for rank, (idx, p) in enumerate(indexed):
        running = max(running, (m - rank) * p)
        adjusted[idx] = min(1.0, running)
    return adjusted


def cached_share(records, arm):
    prompt = sum(r.get("prompt_tokens") or 0 for r in records if r["arm"] == arm)
    cached = sum(r.get("cached_tokens") or 0 for r in records if r["arm"] == arm)
    return (cached / prompt) if prompt else None


def percentile(xs, q):
    """Linear-interpolation percentile; None-safe."""
    xs = sorted(x for x in xs if x is not None)
    if not xs:
        return None
    if len(xs) == 1:
        return round(xs[0], 4)
    k = (len(xs) - 1) * q
    lo = int(k)
    hi = min(lo + 1, len(xs) - 1)
    return round(xs[lo] + (xs[hi] - xs[lo]) * (k - lo), 4)
