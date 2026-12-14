# Benchmarking Sarvam's Token Factory

An independent, pre-registered benchmark of [Sarvam](https://www.sarvam.ai/)'s
Token Factory inference platform. It compares Sarvam's own `sarvam-105b`
against the open-weight models Sarvam hosts beside it — on the same GPUs, the
same cache, the same control plane, the same endpoint. Only the model changes.

Everything here is reproducible from one API key for well under a dollar. The
runs that produced the published numbers cost **₹12.59 (US$0.14)**.

> **📄 Read the write-up: [Sarvam Didn't Abandon the Foundation Model. It Went
> After the Electricity.](docs/ARTICLE.md)** — the argument, the diagrams, and
> the three numbers I had to retract.

## Why this comparison

Cross-provider benchmarks confound model, hardware, kernels, routing and
precision all at once. Holding the serving stack constant and varying only the
model is a cleaner question, and it is the one a builder in India actually
faces: is the Indian model the better buy than the Chinese model sitting next
to it on the same platform?

## What it found

Run 2026-12-09, six arms, 30 tasks, 3 repetitions, 540 requests.
Full tables: [docs/RESULTS-2026-12-09.md](docs/RESULTS-2026-12-09.md).

**1. The platform default is the expensive one.** `sarvam-105b` ships with
reasoning on. On these tasks that costs **~10x the money and 1.56 seconds of
extra latency** (Wilcoxon p = 1.7e-6) and buys no measurable accuracy. Worse,
a team porting an OpenAI-shaped client with its usual `max_tokens` of 200–300
gets empty or truncated responses, because reasoning consumes the budget
before any visible text. An earlier run of this harness, with those values,
scored Sarvam at 21% — a result that measured nothing but a misconfiguration.

**2. Reasoning off is fast and cheap, but the size of the win depends entirely
on your cache hit rate.** Against DeepSeek V4.1 Flash (₹25 / ₹0.50 / ₹105 per
1M), paired on the 30 tasks both arms completed, bootstrap over tasks:

| | DeepSeek cost per successful task, vs Sarvam |
|---|---|
| no cache for either arm | **2.36x** [2.27, 2.60] |
| full cache for both | **7.45x** [5.71, 10.47] |

> Corrected 2026-12-14. These read 1.34x and 4.21x until then, computed against
> a DeepSeek price of ₹14 / ₹0.25 / ₹55 that was never its published rate, and
> described as tariff-matched to `sarvam-105b`. It is not: the cached-input
> rate is 2x and output 4.2x. The error understated Sarvam's cost advantage.

Quote one of those numbers with its assumption, never a single headline. See
[Known limitations](#known-limitations) for why the as-billed figure in the
raw data is not citable.

**3. The Indic tokenizer advantage is the finding that survives.** Identical
sentences, measured through the API ([probes/tokenizer_probe.py](probes/tokenizer_probe.py)):

| Language | `sarvam-105b` | `gemma4` | `qwen38-27b` | `deepseek-v4.1` | `glm5.3-flash` |
|---|---:|---:|---:|---:|---:|
| English (control) | 27 | 27 | 27 | 27 | 27 |
| Hinglish | 40 | 40 | 49 | 51 | 50 |
| Hindi | 36 | 36 | 50 | 77 | **118** |
| Marathi | 32 | 32 | 60 | 81 | **120** |
| Tamil | 31 | 31 | 67 | 73 | **194** |

English is identical on all five models, which validates the method. GLM then
needs **6.3x** more tokens for the same Tamil sentence. Multiplied by list
price, Hindi *meaning* costs ₹2.73 per million characters on `sarvam-105b`
against ₹12.07 on `glm5.3-flash` — **4.4x**, and 8.4x on Tamil. This is
arithmetic, not promotion: it is the one advantage that survives the
introductory pricing expiring at the end of 2026.

Note honestly: `gemma4` matches `sarvam-105b` token for token on every
language, which strongly suggests a shared tokenizer lineage. The advantage is
real against the Chinese models and is probably not proprietary.

**4. The cache is strictly prefix-keyed.** 128 random characters at position 0
drop the cached share to **exactly zero** on all three models tested; the same
entropy at the end leaves it at ~0.97. Sarvam's own model caches 99.7% of an
identical prefix where GLM-5.3 Flash caches 83.3% — the one difference measured
here that is unambiguously serving engineering rather than pricing.

**5. No accuracy difference was detected, and the study is not powered to find
one.** Exact McNemar gives p = 1.000 against every arm. At n = 30 paired tasks
the test needs about six discordant pairs to reach significance; this run
produced one. Accuracy claims are therefore not made. This was stated in the
plan before the run, not after seeing the result.

## Install and run

```bash
git clone https://github.com/dpaul0501/sarvam-token-factory-bench
cd sarvam-token-factory-bench
pip install -r requirements-dev.txt
cp .env.example .env        # add your SARVAM_API_KEY

python -m pytest -q                              # 129 offline tests, no key needed
PYTHONPATH=src python -m sarvambench.cli estimate # projected spend, no API calls
PYTHONPATH=src python -m sarvambench.cli run --repetitions 3 --cache-bust \
    --budget-usd 5 --out data/results.jsonl
PYTHONPATH=src python -m sarvambench.cli report data/results.jsonl
```

`estimate` projects spend from the real task set before any paid call, and
`run` **refuses to start** if the projection exceeds `--budget-usd`. Use
`--cache-bust` for any cost comparison: it prepends unique entropy at position
0 so no arm can inherit another arm's prefix cache.

Probes are standalone:

```bash
python probes/tokenizer_probe.py     # tokens per language per model
python probes/cache_probe.py         # prefix-cache mechanism + validity gate
```

## Method

The method is fixed in [ANALYSIS-PLAN.md](ANALYSIS-PLAN.md), written before the
run. Its SHA-256 is recorded in every results file alongside the git commit, so
any number can be tied to the exact code and plan that produced it.

- **The independent unit is the task (n = 30), not the request.** Three
  repetitions measure determinism, not sample size; counting 90 would treat
  three samples of one item as three items. Observed determinism: 177 of 180
  cells agree (98.3%).
- **Scoring is mechanical.** JSON subset, anchored token match, or regex. No
  LLM judging. 129 unit tests cover the scorer, including degenerate inputs.
- **Cost per successful task** is total spend *including failures* divided by
  successes, with a percentile bootstrap over tasks (10,000 resamples), because
  it is a ratio of two random quantities.
- **Wilson intervals** for proportions, never the normal approximation, which
  has zero width at p = 1. **Exact McNemar** and **Wilcoxon signed-rank** for
  paired comparisons, with **Hodges–Lehmann** as the latency effect size and
  **Holm–Bonferroni** across the secondary family.
- **Arm order is rotated per repetition** (Latin square). Errors count as
  failures with no silent retry. Temperature 0. TTFT is the first *visible*
  content delta; reasoning deltas are counted separately and are never a first
  token.

## Known limitations

Read these before quoting anything.

- **The as-billed cost ratios in the archived 2026-11-30 and 2026-12-09 data
  are confounded by arm ordering** and are not citable. Two arms share a model
  and ran back to back, so the second inherited the first's prefix cache
  (cached share 0.994 against ~0.64 elsewhere). Use the cache-neutral columns,
  or re-run with `--cache-bust`. Documented as D1/D2 in the plan and defect 2
  in [docs/CODE-AUDIT.md](docs/CODE-AUDIT.md).
- **No cross-provider claim is supported.** Every arm runs on Sarvam's
  infrastructure. The `CROSS_PROVIDER` arms exist but their prices and model
  ids are **unverified**, and the CLI refuses them without an explicit flag.
  Nothing here says anything about India-hosted versus global serving.
- **Latency is not comparable across runs.** Absolute TTFT fell for every arm
  between 2026-11-30 and 2026-12-09. Only within-run paired comparisons are
  reported, and the client was not in an Indian datacentre.
- **Thirty tasks is a small set.** Treat the direction as solid and the third
  decimal as noise.
- **These tasks do not reward deliberation.** They are classification,
  extraction and short structured output. "Reasoning is a tax" is true here and
  untested on genuinely hard reasoning.
- **`hindi-07` is a contestable label** and carries most of the failures. It is
  flagged as contestable in the code and in every report.
- **Prices expire.** Introductory pricing on `sarvam-105b`,
  `sarvam-105b-conversations` and `deepseekv4.1-flash-1017` runs only to the
  end of 2026. Re-verify against the
  [pricing page](https://docs.sarvam.ai/api/getting-started/pricing) before any
  later run.
- **Five models are gated** behind Provisioned Throughput and not callable on a
  standard key: `kimi-k3`, `kimi-k3.1-pro`, `mimo-v2.6-flash`,
  `mimo-v2.6-pro`, `deepseekv4-pro`.

## Layout

```
src/sarvambench/     providers, tasks, scoring, runner, stats, report, cli
probes/              tokenizer and prefix-cache probes
tests/               129 offline tests
data/                raw results, cache probe, tokenizer measurements
docs/CODE-AUDIT.md   line-by-line audit of the original scripts, with severities
docs/RESULTS-*.md    generated tables; nothing typed by hand
ANALYSIS-PLAN.md     the pre-registered method, plus every deviation
```

## Honesty about this repository's own history

[docs/CODE-AUDIT.md](docs/CODE-AUDIT.md) records a line-by-line audit of the
first version of these scripts. It found three defects that invalidated
published numbers, including long-context checks where the expected answer
`"6"` appeared 99 times in the document, so any response containing a 6 scored
correct. All three are fixed, each has a regression test, and the plan records
the corrections as dated deviations rather than quietly restating the results.

A benchmark that cannot survive its own author reading the failure log is not
reporting model quality.

## Licence

MIT. Not affiliated with Sarvam AI. All prices and model behaviour were read
from Sarvam's public documentation and API on the dates stated.
