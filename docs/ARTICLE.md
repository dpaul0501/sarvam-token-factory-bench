# India's Cheapest Hindi Tokens

*Sarvam serves Indic text cheaper than anyone else on its platform, and the
advantage is inherited from Gemma rather than built — but serving is still the
only route left to the compute and the data a training run needs.*

On 16 November Sarvam opened Token Factory: its own 105-billion-parameter model
served from Mumbai alongside GLM, DeepSeek, Gemma, Qwen and Kimi, all behind one
OpenAI-compatible endpoint. The pricing page lists fourteen models. Eleven of
them Sarvam did not train.

That looks like a model lab giving up on models. The pricing page says something
different, and so does the API. I ran 1,100 requests against it, and the
interesting number is not a benchmark score. It is what a sentence of Hindi
costs.

## Hindi is three times more expensive on a Chinese model

Tokenizers are trained, and what they are trained on decides how many tokens a
language costs. Send the same Hindi sentence to five models on Token Factory and
the token counts diverge by a factor of three. Send Tamil and it is six.

| Language | sarvam-105b | gemma4 | qwen38-27b | deepseek-v4.1 | glm5.3-flash |
|---|---:|---:|---:|---:|---:|
| English | 27 | 27 | 27 | 27 | 27 |
| Hinglish | 40 | 40 | 49 | 51 | 50 |
| Hindi | 36 | 36 | 50 | 77 | 118 |
| Marathi | 32 | 32 | 60 | 81 | 120 |
| Tamil | 31 | 31 | 67 | 73 | 194 |

English is 27 tokens on all five, which is the control: the method is counting
tokenizer behaviour and not something else. Tamil on GLM-5.3 Flash is 194.

Price follows. GLM lists at ₹13.5 per million input tokens against Sarvam's ₹10 —
a 35% gap that looks survivable until you multiply it by the token count. A
million characters of Hindi costs ₹2.73 on `sarvam-105b` and ₹12.07 on
`glm5.3-flash`. On Tamil the ratio reaches 8.4.

This is the one advantage in Sarvam's position that cannot be matched by
discounting, because it is not a price. A competitor that cuts its rate in half
still needs three times as many tokens to say the same thing in Hindi.

One qualification matters. `gemma4` returns identical counts to `sarvam-105b` on
every language tested — 36, 32, 31, 40, 27. That is a shared tokenizer lineage,
not a coincidence. Sarvam's Indic efficiency is real against the Chinese models
and appears to be inherited from Gemma rather than built.

## What a correct answer costs

List prices are not costs. A model that reasons for 400 tokens before answering
a classification question bills those tokens as output. A model that returns
malformed JSON bills you and gives you nothing. The number a buyer needs is cost
per successful task, with failures included in the numerator.

I measured it over 30 tasks — ten English coding and structured-output, ten Hindi
and Hinglish support triage, ten long-context document QA at roughly 10K tokens —
run three times against six configurations on the same endpoint. Every task
passes or fails a mechanical check. No model grades another.

The result depends almost entirely on one thing: how much of your prompt is
already in cache.

| Against sarvam-105b, reasoning off | Uncached traffic | Fully cached |
|---|---:|---:|
| deepseekv4.1-flash | 1.34x | 4.21x |
| glm5.3-flash | 1.25x | 7.07x |
| sarvam-105b, reasoning on | 1.43x | 11.66x |
| gemma4 | 3.50x | 27.70x |

DeepSeek V4.1 Flash is the comparison that matters, because Sarvam prices its
cached input at ₹0.25 per million and DeepSeek's is also ₹0.25. Holding the
cached rate equal removes the tariff from the comparison and leaves the model. On
cold traffic Sarvam is about a third cheaper per correct answer. On agent traffic
with a long stable system prompt, four times.

The spread between those columns is wider than the gap between any two models, so
a single cost multiple for Token Factory is not a meaningful number without the
workload attached.

The cache is strictly prefix-keyed, which is what produces the spread. A
hundred and twenty-eight random characters at the front of a prompt drop its
cached share to zero on every model tested. The same characters at the end leave
it at 0.97. Prefix matching runs left to right and stops at the first difference,
so a prompt that varies early pays full price for everything after it. Agent
traffic with a long stable system prompt sits at the cheap end of that by
construction. A retrieval pipeline that pastes fetched chunks above its
instructions sits at the expensive end, and the fix is ordering, not spend.

On identical prompts, `sarvam-105b` caches 99.7% where `glm5.3-flash` caches
83.3%. Same hardware, same cache, same control plane. That 16-point difference is
serving engineering rather than pricing, and it is the only thing measured here
that is.

## The default configuration returns nothing

`sarvam-105b` reasons before it answers unless told not to. Reasoning tokens are
billed as output and drawn from the same `max_tokens` budget as the answer, and
they are emitted first.

A median request on the Hindi triage set produced 2,692 characters of reasoning
to classify a one-line support message. At `max_tokens=300` — the value most
OpenAI-shaped clients carry by default — the budget is gone before the first
visible character. The response arrives empty. Raising the budget to 2,000
tokens is enough to clear the median reasoning block and get an answer back.

Setting `reasoning_effort: "none"` takes median time to first visible token from
2.02 seconds to 0.65, and makes the same weights the fastest configuration on
the platform. It costs roughly a tenth as much. On these tasks it loses no
accuracy.

Sarvam also ships `sarvam-105b-conversations`, the same weights with reasoning
off by endpoint. It is indistinguishable from the flag: 1.00x the cost, 17ms
apart on first-token latency.

None of these tasks reward deliberation. They are classification, extraction and
short structured output, which is what most production traffic is. On genuinely
hard reasoning the trade would look different, and this does not test that.

## The price history says the discount is strategic

Sarvam's pricing page from 15 August is in the Internet Archive. Comparing it to
today separates serving efficiency from pricing decisions, because `gemma4` runs
on the same GPUs, the same cache and the same control plane as `sarvam-105b`.

| Blended price, Aug 15 → Dec 9 2026 | Change |
|---|---:|
| sarvam-105b | −65.8% |
| gemma4 | −3.1% |
| glm5.2 → glm5.3 | −3.1% |

Cached input on `sarvam-105b` went from ₹10.98 to ₹0.25, a 97.7% cut, against
Gemma's 27%.

The arithmetic checks out against Sarvam's own claim: the August blend at 3:1 is
₹40.26, or $0.447 at ₹90 per dollar, and Sarvam's 1711 announcement says the
blended price fell from $0.44 to $0.15. Today's list gives $0.153.

If serving had become three times more efficient, Gemma would have gotten cheaper
too. It did not. Some of the 66% is the 1711 post-training work, which is real
and model-specific. The rest is a decision about margin on the one model where
Sarvam sets the margin.

That is not the behaviour of a platform trying to win as a neutral marketplace.
It is the behaviour of a platform using hosted models to fund and route traffic
toward its own.

## Why serve other people's models at all

A B200 cluster costs the same whether it is training or idle, and it depreciates
on a three-to-four-year clock. Training runs do not fill it. The gaps between
them are the expensive part, and inference is what fits in the gaps.

That is the financial argument, and it is the one usually made. The operational
argument is stronger. You cannot specify a serving stack, or choose what to
post-train for, without knowing what the traffic looks like: prompt length
distributions, concurrency shape, cache hit structure, language mix, tool-call
patterns. The `sarvam-105b-1711` checkpoint was post-trained for tool calling,
instruction following and agentic tasks. Those are choices made after watching
requests arrive, not from a research roadmap.

Serving other labs' weights buys utilisation, revenue, and a picture of the
workload. For a company whose compute came from a government allocation rather
than a balance sheet, all three are scarce.

## Krutrim ran this and it did not work

Ola's AI company put DeepSeek R1 on its Indian cloud on 31 January 2025 — eleven
days after R1 shipped, four days before Krutrim open-sourced its own flagship.
Rupee-priced, Indian-hosted, third-party open weights. Llama 4 followed in April.

Headcount went from 550-plus in August 2025 to roughly 150 by March 2026, and to
20–30 after a July 2026 layoff round that cut half the remaining staff. The
foundation-model and chip programmes were paused in late 2025. Kruti, the
consumer assistant, left the app stores around April 2026 without an
announcement. Public reporting stops in July 2026.

Four things separate that outcome from Sarvam's position.

Krutrim's revenue was roughly 90% intra-group. In May 2025 its founder moved all
of Ola's workloads off Azure onto Krutrim Cloud in a week and announced that
Azure spend was zero. Internal traffic produces revenue and no information: no
pricing signal, no feature pressure, no sense of what an external buyer needs. By
January 2026 the cloud business was reported to have no significant external
customers.

Its infrastructure claims were announcements. "India's first GB200 cluster,
go-live March 2025" was never confirmed live by Krutrim, by NVIDIA or by anyone
else. "India's largest supercomputer by end of 2025" has no reported outcome. The
1 GW by 2028 target has no published progress. No GPU count, megawatt figure or
site list has ever appeared.

Its capital ran out. One external round, ever: about $50M in January 2024. The
$230M that followed in February 2025 came from the founder's family office. A
₹10,000 crore pledge did not materialise, and there has been no valuation mark
since January 2024.

And its own model was not worth switching to. The flagship was 12B parameters.
Krutrim's arXiv paper reports roughly 33% hallucination on factual questions and
an 18.93% launch error rate; its model card concedes the model's size "left a lot
to be desired." The open weights drew about a thousand downloads a month.

Sarvam clears the fourth test — `sarvam-105b` is competitive on the benchmarks it
reports, and the measurements here show the serving is fast and the Indic
tokenizer is a genuine cost advantage. The first three are not observable from
outside.

## What serving does not teach you

Inference and training share more than the discourse admits. Both run on the same
silicon in the same buildings and demand the same operational competence: kernel
work, numerics, fleet health, failure detection, scheduling. Sarvam's launch post
names a missing activation clamp in a decode kernel and a cache lookup anchored
at the wrong position, then reports the fixes. That is the texture of a team that
can debug a cluster.

They diverge on one axis, and it is the decisive one. Training is bound by
collective interconnect bandwidth — a run across a thousand GPUs is an
all-reduce problem. Inference barely touches the fabric. `sarvam-105b` fits
inside a single B200: roughly 53GB at NVFP4 against about 180GB of HBM, leaving
the rest for KV cache. That single-GPU fit is probably why the model is 105B
rather than 70B or 150B. It is a memory-fit number, which is why it is not round.

So an inference business can run perfectly on capacity that cannot train a
frontier model. Serving buys utilisation, revenue and workload knowledge. It does
not buy an interconnect.

Which makes Sarvam's trillion-parameter model, targeted for February 2027, the
test. The question is whether its capacity has the collective bandwidth for a
run that size or only the HBM to serve one. Nobody has asked.

Two deadlines press on the answer. The open-weight licences Token Factory depends
on are tightening: GLM-5.3 left MIT in August 2026 for a licence requiring
security review of large serving operators, and Kimi K3 requires negotiation
above $20M of revenue in any twelve months. And the economics are thinning. Open
weights reached roughly 78% of tokens on OpenRouter by late November 2026 but
about a quarter of spend; in enterprise it is 19% of tokens and 4% of spend, down
from 6%. Blended price per million paid tokens fell roughly 84% across 2026.

A serving business on those terms is a volume business with a shrinking revenue
share, built on licences its suppliers are revising. It can fund a model lab for
a while. It cannot be the destination.

Which makes the thesis testable on a schedule. The introductory rates on
`sarvam-105b` expire at the end of 2026, so the first check is whether Indic
pricing holds into 2027 without them — a serving business would let it drift
toward the Gemma line. The second is whether a Sarvam model appears whose
tokenizer is not Gemma's, since that is the point at which the Indic advantage
stops being inherited. The third is a training run at a scale the serving fleet
cannot absorb: the fabric is what inference never exercises, and nothing on
Token Factory demonstrates it. If none of those has happened by the end of 2027,
the consensus reading was right and this one was wrong.

---

## How this was measured

Six configurations on `api.sarvam.ai`, 30 tasks, 3 repetitions, 540 scored
requests plus tokenizer and cache probes. Total spend ₹12.59. The method was
fixed in writing before the run and its hash is recorded in every results file
alongside the git commit.

The independent unit is the task, n=30, not the request. Cost per successful task
is total spend including failures divided by successes, with a percentile
bootstrap over tasks. Proportions use Wilson intervals; paired comparisons use
exact McNemar for accuracy and Wilcoxon signed-rank for latency.

**No accuracy difference was detected between any two arms** (McNemar p = 1.000
throughout), and at n=30 the design cannot detect one: it needs about six
discordant task pairs and produced one. Latency and cost differences are large
and significant; accuracy claims are not made.

Two corrections to earlier versions of this work. Cost ratios published before
2026-12-09 were confounded by arm ordering — two configurations shared a model
and ran consecutively, so the second inherited the first's warm cache — and the
cache-neutral brackets above replace them. An audit of the harness also found
five of ten long-context checks accepting wrong answers, because numbered filler
lines put stray digits through the documents; those tasks were rewritten and the
run repeated.

All three arms run on Sarvam's infrastructure, so nothing here compares Indian
serving against Together, Fireworks or DeepInfra. The client was not in an Indian
datacentre, so absolute latencies are not comparable across runs — only the
paired within-run differences. Thirty tasks is a small set. Introductory pricing
on `sarvam-105b` and `deepseekv4.1-flash-1017` expires at the end of 2026.

Code, raw data and the full audit are in the repository. Corrections welcome.
