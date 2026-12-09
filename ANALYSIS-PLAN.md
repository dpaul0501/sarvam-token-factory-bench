# Pre-registered analysis plan

Written 2026-12-09, before the baseline run. Committed before any new paid call.
Any deviation is reported in the article as a deviation, with reasons.

## 1. Unit of analysis

The independent unit is the **task** (n = 30), not the request. Three repetitions
measure determinism, not sample size. A task counts as passed for an arm when a
majority of its repetitions pass. Reporting n = 90 would treat three samples of
the same item as three items and overstate precision by sqrt(3).

Determinism is reported separately: the fraction of task/arm cells whose
repetitions disagree. Observed in the 2026-11-30 run: 1 of 90 cells.

## 2. Primary endpoint (one, fixed in advance)

**Cost in INR per successful task, `sarvam-105b` (reasoning off) against
`deepseekv4.1-flash-1017`.**

DeepSeek V4.1 Flash is the reference arm because its cached-input price (Rs 0.25
per 1M) is identical to sarvam-105b's. Holding the cache rate constant isolates
model behaviour from pricing tier. GLM-5.3 Flash is a secondary arm: at Rs 2.5
cached it confounds model and tariff.

Uncertainty: percentile bootstrap over tasks, 10,000 resamples, resampling whole
tasks and recomputing total cost / total successes. Cost per success is a ratio
of two random quantities; its interval is not propagated analytically.

## 3. Secondary endpoints

- TTFT: median and p95, bootstrap CIs. Paired comparison by **Wilcoxon
  signed-rank** on per-task medians, with the **Hodges-Lehmann** estimator as
  the effect size in milliseconds. Distributions are right-skewed, so no means.
- Success rate: Wilson score interval (never the normal approximation, which is
  degenerate at p = 1). Paired comparison by **exact McNemar**.
- Cached-token share: fraction of prompt tokens billed as cached, per arm.

Holm-Bonferroni across the secondary family. The primary endpoint is not
corrected, because it is one pre-specified test.

## 4. Power, stated before the run

At n = 30 paired tasks, exact McNemar needs about 6 discordant pairs in one
direction for p < 0.05. The 2026-11-30 run produced **one**.

Therefore: **this design is powered for cost and latency and underpowered for
accuracy.** Effects of 10x and 1.3 seconds are detected at p < 1e-5. An accuracy
difference of 3 percentage points is not detectable and will not be claimed.
Equal accuracy is reported as "no difference detected", never as "equivalent".

## 5. What gets claimed, and what does not

Claimed:
- Cost ratios, with bootstrap intervals.
- TTFT differences, with Wilcoxon p and HL effect size.
- Configuration effects (reasoning on vs off), which are large on both.

Not claimed:
- That any arm is more accurate than another. (McNemar p = 1.000, all pairs.)
- Anything about cross-provider serving. No non-Sarvam arm is in this run.
- Anything about cache behaviour until the probe in section 6 passes its own
  validity check.

## 6. Cache probe validity check (must pass before any cache claim)

The 2026-11-30 probe failed: the unique-prefix cold control billed essentially
the same cached tokens as the warm arm, and the sarvam-105b arm reported 99.7%
of all prompt tokens as cached across tasks with deliberately distinct prompts.

The probe is only valid if, on the cold control, cached_tokens / prompt_tokens
is below 0.10. If it is not, no cache claim is published and the anomaly is
reported as an open question, with the arithmetic shown.

## 7. Arms

Confirmed callable 2026-12-09. Gated (provisioned throughput, not enabled):
kimi-k3, kimi-k3.1-pro, mimo-v2.6-flash, mimo-v2.6-pro, deepseekv4-pro.

| Arm | Model | Config | Rs in / cached / out |
|---|---|---|---|
| s105b-noreason | sarvam-105b | reasoning_effort=none | 10 / 0.25 / 25 |
| s105b-reasoning | sarvam-105b | default, max_tokens floor 2000 | 10 / 0.25 / 25 |
| s105b-conversations | sarvam-105b-conversations | default | 10 / 0.25 / 25 |
| dsv41-flash | deepseekv4.1-flash-1017 | default | 14 / 0.25 / 55 |
| glm53-flash | glm5.3-flash | default | 13.5 / 2.5 / 45 |
| gemma4 | gemma4 | default | 35 / 10 / 90 |

Rate limit: 50 req/min on default models; sarvam-105b has its own group.

## 8. Stopping rule

The run is specified in full above and stops when it completes. No arm is added,
dropped or re-run after seeing results. Failures are reported, never retried
silently. Budget cap USD 5, enforced by --budget-usd before the first paid call.

---

# Deviations and corrections (appended 2026-12-09, after the six-arm run)

## D1. Arm-ordering confound invalidates the as-billed primary endpoint

The harness runs arms in a fixed order within each repetition block:
s105b-reasoning, s105b-noreason, s105b-conversations, dsv41-flash, gemma4,
glm53-flash. The first two are **the same model** (sarvam-105b) on **the same
prompts**. The cache is prefix-keyed (proven by cache_probe.py). So
s105b-reasoning warms the prefix cache and s105b-noreason, running immediately
after, hits it.

Measured cached share bears this out:

| arm | cached / prompt |
|---|---|
| s105b-noreason | **0.994** |
| s105b-conversations | 0.669 |
| s105b-reasoning | 0.669 |
| gemma4 | 0.643 |
| dsv41-flash | 0.637 |
| glm53-flash | 0.545 |

Every arm sits near 0.64 except the one that ran second on an already-warmed
model. The as-billed ratios (13.70x against dsv41-flash, 8.33x against
sarvam-105b-conversations) therefore measure **arm order**, not model economics.

The 2026-11-30 run has the same defect: its 10.6x headline is contaminated the
same way.

## D2. Replacement analysis: cache-neutral bracketing

Rather than discard the run, cost is recomputed from the observed token counts
under two counterfactuals that apply the same cache assumption to every arm:

| arm | no cache (x) | full cache (x) |
|---|---|---|
| s105b-noreason | 1.00 (ref) | 1.00 (ref) |
| s105b-conversations | 1.00 [1.00,1.00] | 0.99 [0.98,1.00] |
| glm53-flash | 1.25 [1.20,1.38] | 7.07 [6.01,7.96] |
| dsv41-flash | 1.34 [1.27,1.50] | 4.21 [3.10,6.30] |
| s105b-reasoning | 1.43 [1.24,1.87] | 11.66 [8.18,17.69] |
| gemma4 | 3.50 [3.49,3.50] | 27.70 [21.44,31.58] |

The true ratio for any real workload lies between these columns, set by that
workload's cache hit rate. Published claims must state which column they use.

## D3. Required fix for the next run

Counterbalance arm order across repetitions (Latin square), or prepend a
per-(arm, task, repetition) random 128-char block at position 0 so no arm
inherits another's cache. The deliberate cache measurement stays in
cache_probe.py, where warm and cold are controlled on purpose.

## D4. Confirmed finding that survives D1

sarvam-105b with reasoning_effort="none" and sarvam-105b-conversations are
economically and statistically indistinguishable: 1.00x and 0.99x under both
counterfactuals, TTFT Wilcoxon p = 0.28. The flag and the dedicated endpoint are
interchangeable.

## D5. Accuracy, as pre-registered: still no difference detected

Exact McNemar, task level, against s105b-noreason: dsv41-flash p = 1.000
(0 discordant), gemma4 p = 1.000 (0), glm53-flash p = 1.000 (1),
s105b-reasoning p = 1.000 (1). Section 4 holds: underpowered for accuracy, and
no accuracy claim is made.

## D6. Latency, as pre-registered

Wilcoxon on paired per-task median TTFT, against s105b-noreason:
dsv41-flash -419 ms (p = 1.7e-6), glm53-flash -238 ms (p = 1.7e-6),
s105b-reasoning -1557 ms (p = 1.7e-6), gemma4 -51 ms (**p = 0.23, no difference
detected**), s105b-conversations +17 ms (p = 0.28, none).

Latency is NOT comparable across the 2026-11-30 and 2026-12-09 runs: absolute
TTFT fell for every arm (network and time of day), so only within-run paired
comparisons are reported.

## D7. Determinism

3 of 180 task/arm cells had disagreeing repetitions (98.3% stable).
