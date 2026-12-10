# Sarvam Didn't Abandon the Foundation Model. It Went After the Electricity.

### An independent, pre-registered benchmark of Token Factory — including the three numbers I had to retract

*Debjyoti Paul · December 2026 · ~14 min read*
*Code, raw data and the analysis plan: [this repository](../README.md)*

---

The consensus on Sarvam goes something like this. A company funded to build
India's foundation model has quietly become a GPU reseller. It launched Token
Factory in November and the headline was not a model — it was a price list,
most of it for Chinese weights it did not train. Another sovereign-AI story
collapsing into infrastructure-as-a-service.

I think that reading has the sequence backwards, and I spent ₹12.59 finding
out.

Not on opinion. On 1,100 API requests, a pre-registered analysis plan, and a
tokenizer probe that turned up the only advantage in this entire story that
cannot be bought, subsidised or announced away.

Three of my own published numbers did not survive. Those are in here too,
because a benchmark whose author will not print the retraction is marketing.

---

## The gate nobody prices in

Start with the thing the model-launch coverage skips.

You cannot build a frontier AI industry on bad infrastructure, in exactly the
way you cannot build a manufacturing industry on unreliable power and broken
roads. For AI the road is GPUs and the engineering layer that makes them
useful: kernels, schedulers, caches, quantisation, fleet operations. Without
that layer, neither training nor inference scales. Every parameter count is
downstream of it.

But infrastructure has a property that models do not. **Build it with no
demand attached and you own a depreciating asset and a payroll, with nobody
paying.** A B200 cluster idle between training runs is a stranded asset losing
value on a three-to-four-year clock. The capital cost arrives on day one. The
revenue arrives when you have customers, and customers arrive when the thing
works.

> Serving other people's models is how you make the training cluster pay for
> itself while you learn to use it.

There is a second problem, subtler and more damaging, and it is the one I think
the coverage misses entirely. **Build infrastructure without demand and you do
not know what to build.** You cannot specify a serving stack — or a training
objective — without knowing the real workload: prompt length distributions,
concurrency shape, cache hit structure, language mix, tool-call patterns.

Sarvam's own release history shows this happening. The `sarvam-105b-1711`
checkpoint was post-trained for tool calling, instruction following and
agentic tasks. That is not a decision you make from a research roadmap. It is a
decision you make after watching what people actually send you.

So the flywheel:

```mermaid
graph LR
    A["Serve open weights<br/>GLM · DeepSeek · Gemma"] --> B["GPU utilisation<br/>+ revenue"]
    A --> C["Workload knowledge<br/>prompt shapes · language mix<br/>failure traces"]
    B --> D["Funds own<br/>training runs"]
    C --> E["Tells you what<br/>to train for"]
    D --> F["Better own model<br/>sarvam-105b-1711"]
    E --> F
    F --> G["Worth graduating<br/>customers to"]
    G --> A
```

Hosting GLM is not a retreat from the model. It is the acquisition channel for
both inputs the model needs.

---

## Correct the analogy, though

Roads and electricity are natural monopolies with regulated returns and
thirty-year asset lives. GPUs depreciate in three to four years, and the B200s
in Sarvam's racks will be superseded. The metal is not the moat.

So the analogy needs one turn of the screw. This is not building the road. **It
is building the trucking company.** The durable asset is operational
capability, not hardware — which is precisely why "you only learn at scale"
is the right conclusion, and why renting GPUs alone would not be a strategy.

---

## Why this works in 2026 and did not in 2024

Here is where the story gets uncomfortable for anyone — me included — who wants
to call this strategy novel.

**Krutrim already ran it.** Ola's AI company put DeepSeek R1 on its Indian
cloud on **31 January 2025 — eleven days after R1 shipped, and four days before
it open-sourced its own flagship.** Rupee-priced, Indian-hosted, third-party
open weights. Llama 4 followed that April. Serve others' models, fund your own:
same play, same country, at the exact inflection.

It did not work. Headcount went from 550-plus in August 2025 to roughly 150 by
March 2026 to **20–30 after a July 2026 layoff round that cut half the
remaining staff.** The foundation-model and chip programmes were paused in late
2025. Kruti, the consumer assistant, vanished from app stores around April 2026
with no announcement. (The public record goes quiet after July 2026; I could
not establish whether the silence means stability or further decline.)

So the strategy is not the insight. The *execution* is. And Krutrim's failure
modes are specific enough to be a checklist.

### Why it failed

**Captive demand is not demand.** FY25 revenue was roughly 90% from Ola group
companies. In May 2025 the founder moved all Ola workloads off Azure onto
Krutrim Cloud in a week and announced Azure spend was zero. That reads as
traction and functions as transfer pricing. It gives you no pricing signal, no
feature pressure, and no idea what an external customer needs — which destroys
the entire point of the exercise. By January 2026, reporting found the cloud
business had no significant external customers.

**Announcements stood in for deployments.** "India's first GB200 cluster,
go-live March 2025." No source — not the company, not NVIDIA — ever confirmed
it went live. "India's largest supercomputer by end of 2025": no outcome
reported. "1 GW of datacentre capacity by 2028": no progress published, ever.
No GPU count, no megawatt figure, no site list.

**The capital could not fund the long haul.** One external round, ever: about
$50M in January 2024. The $230M that followed in February 2025 came from the
founder's own family office. A ₹10,000 crore pledge never materialised. No
valuation mark since January 2024.

**And there was nothing at the hub.** The flagship was 12B parameters.
Krutrim's own arXiv paper reports roughly 33% hallucination on factual
questions and an 18.93% launch error rate. Its own model card concedes the
model's size "left a lot to be desired." The open weights drew about a thousand
HuggingFace downloads a month. Even had the serving business worked, there was
no model worth graduating anyone to.

> The same open-weights wave that makes Sarvam's serving business viable is the
> wave that destroyed Krutrim's model business.

That last line is the real timing argument. Krutrim committed capital to
training in December 2023, before anyone knew what a competitive model cost.
When R1 landed it pivoted in eleven days — a fast and correct read — but by
then two years and most of the money were spent on a model the open-weights
shelf had just obsoleted.

Which is why the question for Sarvam is not whether the strategy is clever. It
is whether the serving is actually good, and whether the demand is actually
external. One of those I can measure.

---

## The measurement

Cross-provider benchmarks confound everything at once: model, hardware,
kernels, routing, precision, network distance. So I did the opposite. I held
the serving stack **completely** constant and varied only the model.

Same GPUs. Same cache. Same control plane. Same Mumbai endpoint. Same client,
same clock, same tasks. Six arms:

| Arm | What it tests |
|---|---|
| `sarvam-105b`, reasoning off | the reference |
| `sarvam-105b`, reasoning on | what the platform default costs |
| `sarvam-105b-conversations` | does the dedicated endpoint differ from the flag? |
| `deepseekv4.1-flash-1017` | **primary baseline** |
| `glm5.3-flash` | secondary |
| `gemma4` | price control |

DeepSeek V4.1 Flash is the primary baseline for one reason that decides the
whole study: **its cached-input price is ₹0.25 per million tokens, identical to
`sarvam-105b`.** GLM's is ₹2.5 — ten times higher. Compare against GLM and you
cannot tell whether you measured the model or the tariff. Compare against
DeepSeek and the tariff is held constant.

Thirty tasks: ten English coding and structured-output, ten Hindi and Hinglish
support triage, ten long-context document QA at roughly 10K tokens. Every task
carries a mechanical check — JSON subset, anchored token match, or regex. No
LLM judging. Three repetitions, 540 scored requests, plus probes.

The method was fixed in an [analysis plan](../ANALYSIS-PLAN.md) written **before
the run**, and its SHA-256 is recorded in every results file next to the git
commit. Pre-registration is not ceremony here. It is the only thing that stops
a study like this from becoming a search for the flattering number.

And it fixed the uncomfortable part in advance: **the independent unit is the
task, n = 30, not the request, n = 90.** Three repetitions of thirty tasks are
thirty items sampled three times. Counting ninety would overstate precision by
√3.

---

## What the numbers say

### 1. The default configuration is a trap

`sarvam-105b` ships with reasoning on. On these tasks that buys nothing and
costs a great deal:

```
Time to first visible token, median (lower is better)

  sarvam-105b, reasoning OFF   ███████ 0.65 s
  sarvam-105b-conversations    ███████ 0.64 s
  gemma4                       ███████ 0.64 s
  glm5.3-flash                 █████████▌ 0.90 s
  deepseekv4.1-flash           ███████████▌ 1.08 s
  sarvam-105b, reasoning ON    ██████████████████████ 2.02 s

  Median reasoning characters emitted before any visible text:
  reasoning ON ....... 1,544      (Hindi triage: 2,692)
  everything else .... 0 – 31
```

Turning reasoning off moves first-token latency by a **median 1,557 ms**
(Wilcoxon signed-rank, p = 1.7 × 10⁻⁶) and cuts cost by roughly an order of
magnitude, for no measurable accuracy change.

The operational failure is worse than the cost. Reasoning tokens are billed as
output tokens and consume the `max_tokens` budget *before any visible text is
emitted*. Port an OpenAI-shaped client with its habitual `max_tokens` of 200 or
300 and you get truncation or silence.

I know, because I did it. An earlier run of this exact harness, with those
values, scored Sarvam at **21% against GLM's 90%**. Output token counts landed
on exactly 300, 200 and 256 — the ceilings, every time. Hindi scored zero with
no first token ever emitted.

That number measured nothing but my own misconfiguration. It is also, I'd
wager, the single most likely way a team mis-evaluates Token Factory in its
first week.

```mermaid
graph LR
    subgraph OFF["reasoning_effort = none"]
        A1["prompt"] --> A2["decode"] --> A3["visible answer<br/>TTFT 0.65 s"]
    end
    subgraph ON["platform default"]
        B1["prompt"] --> B2["reasoning<br/>~1,544 chars<br/>billed as output"] --> B3["decode"] --> B4["visible answer<br/>TTFT 2.02 s"]
        B2 -.->|"max_tokens=300<br/>exhausted here"| B5["truncated<br/>or empty"]
    end
```

Two lines of configuration separate the fastest thing on the platform from a
model that appears broken.

### 2. The cost advantage is real, conditional, and smaller than I first said

This is where I was wrong, so let me show the mechanism.

The cache is **strictly prefix-keyed.** I proved it: 128 random characters at
position 0 drop the cached-token share to **exactly zero** on all three models
tested; the same entropy at the *end* of the prompt leaves it at ~0.97.

```
Cached share of prompt tokens, by where the entropy sits

                        warm    random@head    random@tail
  sarvam-105b           0.997      0.000           0.971
  deepseekv4.1-flash    0.988      0.000           0.973
  glm5.3-flash          0.833      0.000           0.820
```

Which exposed a confound in my own harness. Two of my arms run the *same model*
on the *same prompts*, back to back. The first warmed the cache; the second
inherited it. Cached share: **0.994 for that one arm against ~0.64 for every
other.** My published 10.6x and 13.7x cost ratios were measuring arm order.

Recosting the identical token counts with one cache assumption applied to every
arm gives the honest answer — a bracket, not a headline:

```
Cost per successful task, relative to sarvam-105b (reasoning off)
Bootstrap over tasks, 10,000 resamples, 95% CI

                        no cache for any arm      full cache for every arm
  deepseekv4.1-flash    1.34x  [1.27, 1.50]       4.21x  [3.10,  6.30]
  glm5.3-flash          1.25x  [1.20, 1.38]       7.07x  [6.01,  7.96]
  sarvam-105b reason-on 1.43x  [1.24, 1.87]      11.66x  [8.18, 17.69]
  gemma4                3.50x  [3.49, 3.50]      27.70x [21.44, 31.58]
```

**On uncached traffic Sarvam is 25–34% cheaper per successful task. On
cache-heavy agent workloads with long stable prefixes, four to seven times
cheaper.** Your real number sits between those columns, set by your hit rate.
Anyone quoting a single multiple for this — including me, last week — is
quoting a workload assumption they have not stated.

One clean result fell out of the same analysis: `sarvam-105b-conversations` and
the `reasoning_effort` flag are **economically and statistically
indistinguishable** (1.00x and 0.99x; TTFT p = 0.28). The dedicated endpoint
buys you nothing the flag does not.

### 3. The tokenizer is the finding that survives

Everything above is a pricing decision and can be reversed on 1 January. This
cannot.

Identical sentences, same meaning, counted through the API:

```
Tokens for the same sentence (English control = 27 on every model)

Hindi    sarvam-105b  ████████ 36          gemma4 ████████ 36
         qwen38-27b   ███████████ 50
         deepseek     █████████████████ 77
         glm5.3-flash ██████████████████████████ 118      3.3x

Tamil    sarvam-105b  ███████ 31           gemma4 ███████ 31
         qwen38-27b   ███████████████ 67
         deepseek     ████████████████ 73
         glm5.3-flash ███████████████████████████████████████████ 194   6.3x

Marathi  sarvam-105b  ███████ 32           glm5.3-flash ███████████████████████████ 120   3.8x
```

English comes out at 27 tokens on all five models, which is what tells you the
measurement is sound rather than an artifact.

Multiply by list price and you get the cost of Hindi *meaning* rather than
Hindi tokens:

| Model | ₹ per 1M Hindi characters | vs Sarvam |
|---|---:|---:|
| `sarvam-105b` | 2.73 | — |
| `qwen38-27b` | 6.82 | 2.5x |
| `deepseekv4.1-flash` | 8.16 | 3.0x |
| `gemma4` | 9.56 | 3.5x |
| `glm5.3-flash` | 12.07 | **4.4x** |

On Tamil the gap reaches **8.4x**. No competitor prices around needing three
times as many tokens. It is arithmetic.

**The caveat, stated plainly:** `gemma4` matches `sarvam-105b` token for token
on every language tested. That is near-conclusive evidence of a shared
tokenizer lineage. The advantage is large and real against the Chinese models.
It does not look proprietary.

### 4. No accuracy difference — and the study cannot find one

Exact McNemar against the reference arm: **p = 1.000 for every comparison.**
One discordant task out of thirty. Wilson intervals at n = 30 overlap almost
completely:

| Arm | tasks passed | Wilson 95% CI |
|---|---:|---:|
| Sarvam 105B (reasoning off) | 30/30 | 88.6 – 100% |
| DeepSeek V4.1 Flash | 30/30 | 88.6 – 100% |
| Gemma 4 31B | 30/30 | 88.6 – 100% |
| GLM-5.3 Flash | 29/30 | 83.3 – 99.4% |

At thirty paired tasks, McNemar needs roughly six discordant pairs in one
direction to clear p < 0.05. This design is **powered for cost and latency and
underpowered for accuracy**, and the plan said so before the run. "No
difference detected" is the honest phrasing. Not "equivalent."

Most of the failures land on one Hindi task — a customer who sent ₹8,000 to the
wrong number and wants it reversed. The models call it a refund; my label says
payment failure. The label is defensible and contestable, so it is flagged as
contestable in the code and in every generated report, and no accuracy claim
rests on it.

---

## The awkward finding: price is not evidence of efficiency

I wanted to know whether Sarvam's serving had genuinely improved, so I went to
the Internet Archive. The pricing page from **15 August 2026** is there.

```
₹ per 1M tokens · Aug 15 2026 → Dec 9 2026

sarvam-105b     input  29.28 → 10.00    -66%
                cached 10.98 →  0.25    -97.7%   ◀━━ the whole cost story
                output 73.20 → 25.00    -66%

gemma4          input  36.60 → 35.00     -4.4%
                cached 13.73 → 10.00    -27%
                output 91.50 → 90.00     -1.6%

glm5.2 → 5.3    input 128.10 → 126.00    -1.6%
                output 402.60 → 390.00   -3.1%
```

First, a validation: the August blend at 3:1 is ₹40.26, or **$0.447** at ₹90.
Sarvam's own 1711 post claims the blended price fell from **$0.44 to $0.15**.
Today's list gives $0.153. The archive is reconstructing their real history.

Now the problem. **`gemma4` is a near-perfect control** — a third-party model
on the same GPUs, same cache, same control plane, same window. Its blended
price moved **3.1%**. Sarvam's own model moved **65.8%**.

If serving efficiency had tripled, Gemma would have gotten cheaper too. It
didn't. So the 66% cut is not an efficiency pass-through. It is some mix of the
1711 post-training gain, which is real and model-specific, and a pricing
decision on the one model where Sarvam controls the margin. The cached-input
line — down **97.7%** against Gemma's 27% — is where that shows most starkly,
and it is exactly the lever that produces the cost advantage I measured.

Read one way, that undercuts the "efficient neutral vendor" story. Read the
other way, it is the best evidence for the thesis in this entire article:
**subsidising your own model while holding hosted prices flat is what you do
when the vendor business is a means, not an end.** They are not trying to win a
marketplace. They are using the serving business to drive adoption of their own
weights.

The flywheel is visible in the price list.

---

## What transfers to training, and what does not

The claim that inference infrastructure is training infrastructure needs to be
specific, or it collapses under the first knowledgeable reader.

```mermaid
graph TB
    subgraph T["Transfers from serving"]
        direction LR
        T1["CUDA kernels<br/>FP8 / NVFP4 numerics"]
        T2["Fleet reliability<br/>failure detection"]
        T3["Scheduling, routing<br/>capacity planning"]
        T4["Knowing the<br/>real workload"]
    end
    subgraph N["Does NOT transfer"]
        direction LR
        N1["Data mixture design<br/>filtering, dedup"]
        N2["Loss-spike diagnosis<br/>and recovery"]
        N3["RL environments<br/>reward design"]
        N4["Collective comms<br/>at 1000+ GPUs"]
    end
```

The transfer list is not trivial. Sarvam's launch post names a missing
activation clamp in a decode kernel and a cache lookup anchored at the wrong
position — exactly the competence a pretraining run demands. The NVFP4 build
serving the 1711 weights is the same quantisation skill training needs.

But there is a hard asymmetry, and it is the limit on the whole argument.
**Training is bound by collective interconnect bandwidth. Inference barely
touches the fabric.** `sarvam-105b` fits inside a single B200 — about 53GB at
NVFP4 against roughly 180GB of HBM, leaving room for a great deal of KV cache.
That single-GPU fit is almost certainly why the model is 105B and not 70B or
150B: it is a memory-fit number, which is why it isn't round.

The consequence: you can run a flawless inference business on capacity that
cannot train a frontier model. Serving earns utilisation, revenue and workload
knowledge. **It does not earn you a training fabric.**

---

## What I got wrong

| Claim I published | What it actually was |
|---|---|
| "Sarvam is 10.6x cheaper per successful task" | Arm-ordering confound. The real bracket is 1.34x–4.21x. |
| "Sarvam is more accurate" | McNemar p = 1.000. No difference detected, and the study can't detect one. |
| "Sarvam scores 21% to GLM's 90%" | My own `max_tokens` misconfiguration. Caught before publication. |
| "GLM-5.3 Flash does no reasoning" | It emits 53 characters. A difference of degree, not kind. |
| "Test `sarvam-30b` first — cheapest way to change the conclusion" | It does not exist on Token Factory. It was deprecated before August 2026. |

A line-by-line audit of my own harness found **seventeen defects**, three of
which invalidated published numbers. The worst: five of ten long-context checks
accepted wrong answers, because numbered filler lines scattered digits through
the documents and the expected answer `"6"` appeared **ninety-nine times**. Any
response containing a 6 scored correct.

All of it is in [docs/CODE-AUDIT.md](CODE-AUDIT.md), with severities, and each
defect now has a regression test. The archived cost ratios are marked
not citable rather than quietly restated.

---

## The question to ask, and the date to watch

Two things decide whether this is a flywheel or a pivot, and neither is
measurable from outside.

**Is the demand external?** Krutrim's tell was 90% intra-group revenue. So the
question to put to Sarvam is narrow and answerable: *what share of Token
Factory revenue comes from customers who are not Sarvam, not an affiliate, and
not government?* Everything else in this article is downstream of that number.

**Is the capacity specified for training?** Inference demand converts a capex
problem into a utilisation problem — you buy the cluster once, then fill every
gap between training runs, and the amortised cost of training capacity falls
toward the revenue it displaces. That is a genuinely strong argument. But it
works only if the cluster was specified for training in the first place: fat
non-blocking fabric, uniform nodes. Specify it for inference and you can serve
forever and never train a frontier model on it.

Sarvam has a trillion-parameter model targeted for February 2027. So:

> **Does Sarvam's capacity have the collective bandwidth for a
> trillion-parameter run, or only the HBM to serve one?**

Nobody has asked them. The answer settles the argument.

Two structural facts make the answer urgent. The open-weights shelf Sarvam's
serving business rests on **is being fenced off**: GLM-5.3 left MIT in August
2026 for a custom licence requiring security review of large MaaS operators,
Kimi K3 requires negotiation above $20M in any twelve months, Qwen reintroduced
custom licences at the top end. And the economics are brutal — open weights
reached roughly 78% of tokens on OpenRouter by late November 2026 but still
about a quarter of spend; in enterprise, 19% of tokens and **4% of spend, down
from 6%.** Blended price per million paid tokens fell roughly 84% across 2026.

A pure serving business is a volume business with a collapsing revenue share,
built on licences that are tightening. Both point the same way, and it is the
strongest form of the argument in this piece:

**Token Factory cannot be the destination. It only makes sense as the route.**

---

*Everything here is reproducible from one API key for well under a dollar:
[code](../src/sarvambench), [raw data](../data), [analysis
plan](../ANALYSIS-PLAN.md), [generated tables](RESULTS-2026-12-09.md),
[audit](CODE-AUDIT.md). Corrections welcome as issues — particularly from
Sarvam. Not affiliated with Sarvam AI.*
