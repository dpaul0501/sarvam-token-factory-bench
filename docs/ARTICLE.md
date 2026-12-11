# Sarvam's Token Factory: Distraction or the Right Step?

### Sarvam was chosen under the IndiaAI Mission to build India's sovereign foundation model, and given 4,096 GPUs to do it. In November it opened an inference platform serving mostly models it did not train, and the sovereignty argument restarted. This is an independent measurement of that platform &mdash; 4,600 requests through Token Factory, 13,156 sentences of tokenizer analysis, a translated-MMLU accuracy pass, and every rented model's price checked against four foreign providers &mdash; and what the numbers say about the strategy behind it.

In 2024 the IndiaAI Mission had to answer a question no amount of money makes
easy: who should build the country's own foundation model? Four companies were
selected. Sarvam AI, a Bengaluru startup then barely a year old, received a
₹98.68 crore subsidy for 4,096 NVIDIA H100 GPUs, and with it something harder to
account for — the expectation that a country of 1.4 billion people would
eventually have a frontier model of its own, trained on its own languages and
running on its own soil.

In March 2026 Sarvam delivered the literal part. [Sarvam 105B](https://www.sarvam.ai/blogs/sarvam-30b-105b)
is a Mixture-of-Experts reasoning model trained from scratch on 12 trillion
tokens, with training "conducted entirely in India on compute provided under the
IndiaAI mission," and the weights published for anyone to download. Whatever else
is arguable, that is a foundation model, built in India, given away.

Then, on 16 November, Sarvam launched Token Factory, an inference platform
serving models through a single OpenAI-compatible endpoint, all of them on Indian
GPUs. Of the eight models available at launch, six came from Chinese labs and one
was Sarvam's own.

The reaction was immediate, and the objection is not a frivolous one. A company
funded to build India's model had become a distributor for everybody else's.
[Analytics India Magazine](https://analyticsindiamag.com/ai-features/sarvams-token-factory-sparks-indias-sovereign-ai-debate-again)
reported three days later that Token Factory had restarted India's sovereign AI
debate, and the question underneath it was a legitimate one: if a publicly
subsidised national champion ends up reselling DeepSeek, what did the public
money buy?

Rather than weigh the arguments, I measured the platform — 4,600 requests through
Token Factory's billing path, the published tokenizer files of five model families
run over a standard parallel corpus of 13,156 sentences, four months of pricing
recovered from the Internet Archive, an independent accuracy pass on translated
MMLU, and every rented model's price checked against four foreign providers' own
rate cards. Total spend, ₹123.

Four findings, and they do not all favour the same conclusion.

**On models it did not train, Sarvam has matched the world's price exactly and
cannot beat it.** Its rate for GLM-5.3 Flash is identical to Together's,
Fireworks', Novita's and DeepInfra's; divide its rupee price by their dollar one
and the implied exchange rate is 90.00 in all eight cells. That is a reference
price being converted, not a cost being calculated. Reselling has no pricing
power in it for anyone.

**The advantage that is Sarvam's own comes from its tokenizer, and it lives in
the third tier of Indian languages, not the first.** A million characters of
Hindi costs ₹2.65 on Sarvam's model against ₹12.07 on GLM-5.3 Flash on the same
hardware, because the sentence becomes 3.4 times as many tokens. But on Hindi,
Google's Gemma tokenizes as efficiently as Sarvam does, so that gap is a pricing
decision. Only from Telugu downwards — Punjabi, Odia, and the languages below
them — is the advantage built into the artefact.

**The serving engineering and the pricing are deliberate, not subsidised
coasting.** On identical prompts Sarvam's own model reaches a 99.7% cache hit
where an imported one reaches 83.3%, on the same machines. And between August and
December Sarvam cut its own model's blended price by 65.8% while holding Gemma's
and GLM's at 3.1% — on the same fleet, which makes it a decision rather than an
efficiency gain.

**The model itself is the weakest component on its own platform.** Sarvam's
self-reported MMLU score replicates almost exactly under independent testing,
which is more than its critics expect. But on identical questions it is the least
accurate of the four production models Token Factory serves, and in its
reasoning-enabled configuration — the one its published scores come from — it is
both less accurate and more expensive than models it resells.

Those four findings point at a conclusion neither side of the public argument has
been making, which is where this starts.

## What the argument is really about

The public debate has settled into a question about loyalty: whether an
Indian national champion should be distributing Chinese models. Both the
criticism and the defence accept that framing, and it is the wrong one — not
because the criticism is unserious, but because it measures the wrong thing.

Here is the criticism at full strength, which is worth stating properly before
disputing its frame.

It is worth stating the criticism at full strength first, because the weak
version — that hosting Chinese models is unpatriotic — is easy to knock down and
nobody serious is making it.

The strong version starts in May 2025. Sarvam released Sarvam-M, a
24-billion-parameter open-weight model supporting ten Indian languages, and the
reaction was brutal, for a reason that had nothing to do with China. Sarvam-M
was built on top of Mistral Small, a French model. For a company selected to
build a sovereign foundation model, shipping a fine-tune of somebody else's
weights invited the obvious question. Worse, almost nobody wanted it: 334
downloads on Hugging Face in its first two days. The investor Deedy Das called
the numbers "embarrassing" and pointed out that an open-source model from two
Korean college students had pulled roughly two hundred thousand. Sarvam's
co-founder Pratyush Kumar answered with a promise rather than a defence — "when
we start training the sovereign model, all of this will be put to use."

The adoption problem was not Sarvam's alone. BharatGen's Param-1, another
government-backed model and one trained from scratch, had twelve downloads on
AIKosh around the same time. India's difficulty was never only whether it could
build models. It was whether anyone would use the ones it built.

Read in that light, Token Factory looks less like a strategy and more like a
company following its revenue away from its mandate. And there is a genuinely
technical version of the complaint, which is the one worth answering. JarvisLabs,
a far smaller Indian provider, launched its own token factory roughly two months
before Sarvam's. Atharva Ingle, who works there, benchmarked three open-weight
models across both platforms and reported that JarvisLabs matched or beat Sarvam
on speed and latency. If a startup without a ₹98.68 crore GPU subsidy can serve
tokens as fast as the national champion, then the champion's advantage is capital
and policy rather than engineering — and public money bought a commodity.

Sarvam's investors push back. Hemant Mohapatra of Lightspeed, who holds a stake
and said so, wrote that he "really don't understand why launching a token-factory
product is getting so much criticism thrown" at the company, arguing that critics
badly underestimate the revenue global providers earn hosting models in India.

Then there is the quality question, which Janakiram MSV has pressed twice in
Forbes — first in February 2026, arguing that India's sovereign AI ambitions keep
colliding with what developers actually choose, and again in March, under a
headline that is hard to improve on: [India can train a sovereign model but still
cannot prove it works](https://www.forbes.com/sites/janakirammsv/2026/03/07/india-can-train-a-sovereign-model-but-still-cannot-prove-it-works/). His point is institutional rather than technical. Every
headline benchmark in Sarvam's launch material is self-reported, and India has no
trusted body that independently verifies such claims.

And the quality case has teeth beyond the institutional point.
[Artificial Analysis](https://artificialanalysis.ai/models/sarvam-105b), which
benchmarks models independently and sells nothing to anyone in this story, puts
Sarvam 105B at 18 on its Intelligence Index. GLM-4.5-Air, a comparable
106-billion-parameter open-weight model, scores 23; gpt-oss-120B scores 33. That
ranks Sarvam last in its own weight class rather than ahead of it, which is
awkward next to a launch post claiming the model "matches or outperforms most
open and closed-source frontier models of its class." On Terminal-Bench Hard —
long-horizon agentic work, where an error early compounds into failure later —
Sarvam scores 1.5% against GLM-4.5-Air's 20.5%. On AA-Omniscience, which docks
points for confident wrong answers instead of rewarding coverage, it scores −60.

Those numbers and Sarvam's own cannot both be a complete description. A model
that beats GLM-4.5-Air by three points on MMLU does not then lose to it by
nineteen on agentic work unless the two tests measure very different things —
which they do, and which is the actual answer. But it is an answer Sarvam's own
summary sentence does not offer.

That is the case, and it is a good one. Most of it survives measurement, one part
of it does not survive at all, and one part gets sharper.

The reason this framing misleads is that it treats a serving platform as a
statement of priorities, when the thing it most resembles is a piece of capital
equipment.

A frontier lab is not a model. It is a flywheel. Compute has to be paid for
continuously; serving that compute is how you learn the engineering; the
engineering makes your own model cheaper to run; cheaper running wins traffic;
traffic funds the next training run and tells you what to train on. Every lab
that has reached the frontier is standing on some version of that wheel. India's
real deficit was never the willingness to train a model — it was that nobody had
built the first turn of the wheel, and a flywheel cannot be started at the top.

On that reading, Token Factory is not what a foundation-model company does
instead of building models. It is what one builds so that the GPUs stay busy, the
engineers stay employed and the traffic stays measurable in the years between
training runs. Which makes the useful question not whether the catalogue is
embarrassing, but which parts of that wheel are actually turning. That is
measurable, and the rest of this is the measurement.

## Finding one: on rented models there is no price to win on

The public argument treats Token Factory as a question about sovereignty. For
Sarvam it is also a question about revenue, which makes a narrower one the
important one. On a model that anyone can rent anywhere, can Sarvam sell it for
less than Together, Fireworks, DeepInfra or Novita?

No. And the reason is more useful than the answer: the price is not Sarvam's to
set.

Sarvam's LLM price list carries five models, four of which it did not train.
Checking each against the providers' own pricing pages — the aggregator summaries
that come up first disagree with the primary pages, sometimes by a factor of two —
produces a table that is odd on first reading.

| USD per 1M tokens, input / output | Sarvam | Together | Fireworks | Novita | DeepInfra |
|---|---:|---:|---:|---:|---:|
| GLM 5.3 | 1.400 / 4.333 | 1.26 / 3.96 | 1.40 / 4.40 | 1.40 / 4.40 | 0.563 / 2.50 |
| GLM 5.3 Flash | 0.150 / 0.500 | 0.15 / 0.50 | 0.15 / 0.50 | 0.15 / 0.50 | 0.15 / 0.50 |
| DeepSeek V4.1 Flash 1017 | 0.278 / 1.167 | 0.30 / 1.20 | 0.30 / 1.20 | 0.30 / 1.20 | 0.098 / 0.294 |

List prices from each provider's own pricing page, 11 December 2026. Sarvam
publishes in rupees and is shown converted at ₹90 to the dollar, for reasons that
the next paragraph makes clear. Model names are matched on their full build
strings, including the `1017` suffix, which is what licenses the comparison.

The GLM 5.3 Flash row is the same number five times. That is not a coincidence
of rounding. Sarvam charges ₹13.50 per million input tokens and ₹45 per million
output; divide by the dollar prices every other provider quotes and the implied
exchange rate is 90.00 in all eight cells. Against Fireworks and Novita on the
larger GLM 5.3 it is 90.0 and 88.6. Against the DeepSeek build it is 83.3 and
87.5 — slightly under, which is a real if modest discount. Across every model and
field where the market agrees on a price, the rates Sarvam's list implies fall in
a band of 1.08 from end to end.

A price list does not come out that way by costing out your own fleet. It comes
out that way when you take a published reference price and convert it at a round
₹90. The reference is almost certainly the model owner's own API rate, and
Together, Fireworks and Novita are matching the same number to within 1%.

This matters because of what it implies about the business. Sarvam has achieved
cost parity on other people's models — precisely, to the cent, which is the
condition a serious inference provider has to meet. What it cannot do is beat
them. Nobody can, by pricing: the only quotes below the reference line are
promotions and spare capacity. DeepInfra's GLM 5.3 carries a flagged 38%
discount and its DeepSeek build 51%, both stated as promotional on the page.
Fireworks sells the same models at half price on a spot tier whose own
documentation says that "under heavy load your requests can return 429s."
Measured against those, Sarvam is dearer by a factor of 1.9 to 4.0 — not because
it is inefficient, but because it is quoting list where they are quoting a sale.

One caveat belongs here, and it cuts against the cleanliness of the table.
Identical model names do not guarantee identical artefacts. DeepInfra serves its
GLM 5.3 at four-bit precision and its DeepSeek at eight; Novita and Together
state eight. Sarvam does not publish a precision for any model it serves. Two
providers quoting the same name at different prices may simply be selling
different amounts of the model, and a cheaper quote can be a smaller one.

So the rented half of the catalogue is a business with no pricing power in it.
Sarvam's own model is the only line on the list it sets the price of, and there
the numbers look different.

| INR per 1M tokens | Sarvam 105B | GLM 5.3 Flash | ratio |
|---|---:|---:|---:|
| Input | 10.00 | 13.50 | 0.74 |
| Cached input | 0.25 | 2.50 | 0.10 |
| Output | 25.00 | 45.00 | 0.56 |

Both models on Token Factory, list prices, GST excluded. GLM 5.3 Flash is the
cheapest third-party model Sarvam sells, and because its price is the global
reference price, the right-hand column is also Sarvam's own model against the
cheapest price anyone charges for a comparable rented one.

Sarvam's model undercuts it by 26% on input and 44% on output, and on cached
input by a factor of ten. That is before a single word of Hindi has been
tokenized — which is where the gap stops being a pricing decision and starts
being a property of the artefact.

## Finding two: the advantage Sarvam owns is in the tokenizer

Start with the part of the stack that almost nobody outside the field thinks
about,
because it turns out to carry most of the economics.

A tokenizer is the lookup table that converts text into the integers a model
actually reads. It is trained, like the model, and whatever it was trained on
decides how finely it can chop a given language. Since every commercial API bills
per token, a tokenizer that handles Hindi clumsily is not an inconvenience. It is
a tax, levied on every request, forever.

Sarvam has always claimed this as its own work. Its launch post is specific:
"The Sarvam tokenizer is optimized for efficient tokenization across all 22
scheduled Indian languages, spanning 12 different scripts, directly reducing the
cost and latency of serving," and it is "significantly more efficient for
low-resource languages such as Odia, Santali, and Manipuri (Meitei) compared to
other tokenizers."

The claim is unusually easy to audit, because Sarvam publishes its tokenizer
file and so does Google. Both are byte-pair encoders with a vocabulary of exactly
262,144 tokens, and Sarvam's carries Gemma's fingerprints: the same special-token
layout and the same reserved `<unusedN>` slots, repurposed to hold `<think>` and
`<tool_call>`. The learned vocabularies, though, share only 232,757 entries out
of roughly 255,500. The merge rules differ. The token IDs differ. Sarvam trained
its own tokenizer on Gemma's scaffolding, which is ordinary and sensible practice.

What matters is what the two then do to text, and the answer depends entirely on
which language you test. Run both over
[FLORES-200](https://github.com/facebookresearch/flores/tree/main/flores200) — 1,012
professionally translated sentences per language, the same sentences in every
language, 13,156 in total — and on Hindi, Marathi and Tamil they are
indistinguishable. Below that tier they separate sharply.

| Tokens for the same text, relative to Sarvam | Sarvam | Gemma 3 | DeepSeek V3.1 | Qwen3 | GLM-4.5-Air |
|---|---:|---:|---:|---:|---:|
| English | 1.00 | 1.00 | 1.00 | 1.02 | 1.00 |
| Hindi | 1.00 | 1.00 | 2.13 | 3.43 | 3.64 |
| Tamil | 1.00 | 1.00 | 2.08 | 4.24 | 5.22 |
| Telugu | 1.00 | 1.22 | 2.57 | 4.90 | 5.72 |
| Punjabi | 1.00 | 1.73 | 2.86 | 4.76 | 5.05 |
| Odia | 1.00 | 2.45 | 3.86 | 6.90 | 8.69 |

English lands within 2% across all five, which is the control that tells you the
method is measuring tokenizers rather than sentence lengths. On Hindi, Marathi,
Tamil and Urdu, Sarvam and Gemma are within four tokens of each other across a
thousand sentences. And then, as the languages get smaller, they come apart:
Telugu 1.22, Punjabi 1.73, and Odia — the hardest script in the set — 2.45.

That is exactly the claim Sarvam made. Not "we are better at Indian languages,"
which would have been marketing, but "we are significantly more efficient for
low-resource languages such as Odia," which is a specific, falsifiable statement
about where the engineering went. It holds — and it holds only where they said it
would, which is the difference between a measurement and a slogan. Test Hindi
alone and you would conclude Sarvam had simply adopted Gemma's tokenizer.

One qualification keeps this honest. Sarvam does not have the best Indic
tokenizer in India. [AIM Research's Indic Token Tax benchmark](https://analyticsindiamag.com/ai-news/aim-research-publishes-indic-token-tax-benchmark), published in
December across nineteen tokenizer families, puts Sarvam at 1.39 times its
English rate and the government-backed BharatGen models ahead of it — Param-1 7B
at 1.18, Param2 at 1.22 — with Chariot's Indic Shift leading at 1.17. Sarvam has
the best Indic tokenizer you can actually rent by the million tokens, which is a
narrower claim and the one that pays rent.

A token advantage only matters if it survives contact with a price list, so I
sent the FLORES sentences through Token Factory itself — the same fifty sentences
per language to every model, so that the comparison is paired rather than
averaged across different samples — and converted the result into the only unit
a buyer cares about: what it costs to process a million characters of real text.

| ₹ per million characters of input | `sarvam-105b` | `glm5.3-flash` | `deepseekv4.1-flash-1017` | `qwen38-27b` | `gemma4` |
|---|---:|---:|---:|---:|---:|
| English | 2.07 | 2.78 | 5.16 | 3.77 | 7.26 |
| Hindi | 2.65 | 12.07 | 14.36 | 7.52 | 9.29 |
| Tamil | 2.62 | 18.08 | 13.62 | 8.39 | 9.17 |
| Telugu | 2.87 | 22.56 | 19.00 | 10.53 | 12.49 |
| Odia | 2.96 | 33.40 | 27.49 | 14.42 | 24.68 |

List prices, GST excluded. The published rates for these two models differ by
35%: GLM-5.3 Flash asks ₹13.5 per million input tokens against Sarvam's ₹10. On
English that is roughly what you pay — ₹2.78 against ₹2.07, and nobody would move
a workload over it. On Hindi the same two models are ₹12.07 against ₹2.65. On
Odia, ₹33.40 against ₹2.96.

The reason this is interesting is that it is very hard to discount away. Prices
are a decision, reversible next quarter by anyone with a balance sheet.
Fertility is a property baked into a trained artefact, and a competitor who
halves its rate still needs 3.4 times as many tokens to carry a Hindi sentence
and 8.4 times to carry Odia. For any Indian business whose customers actually
write in Indian languages — a bank's complaints queue, a state helpline, an
insurer's claims notes — that is not a marginal saving. It is a different
cost structure.

It also has a limit, and the limit is Gemma. On Hindi and Tamil, Gemma tokenizes
the text as efficiently as Sarvam does, so Sarvam's threefold advantage there
comes entirely from charging ₹10 where Google's model is served at ₹35 — a
pricing decision, not an engineering one. Only on Telugu and Odia is Sarvam
cheaper on both counts at once. Two independent methods agree closely on this,
which is what makes it trustworthy: the tokenizer files say
Sarvam leads Gemma by 1.22x on Telugu and 2.45x on Odia, and the live API, billed
and metered, says 1.24x and 2.38x.

Which points somewhere narrower than the phrase "Indian languages" suggests, and
it is worth being blunt about it. Hindi is not defensible ground. Gemma
tokenizes it as efficiently as Sarvam does, every frontier lab trains on it, and
on the accuracy pass later in this piece two models Sarvam resells answer Hindi
questions more accurately than Sarvam's own. A moat requires that somebody else
find the ground expensive to take, and Hindi is ground everyone has already taken.

The languages where Sarvam is alone are the ones nobody else has an incentive to
serve: Telugu at 1.22, Punjabi at 1.73, Odia at 2.45, and below those the
languages Sarvam names in its own launch post and this corpus cannot test —
Santali, Manipuri. There is no business case for Google or Z.ai to optimise for
Odia, which is exactly what makes Odia worth owning. The advantage is real, it is
measurable, and it lives in the third tier rather than the first.

The honest consequence is that the market it defends is small today. A bank's
Hindi complaints queue is a large workload that Sarvam wins on price alone; a
state helpline running in Odia is a small workload that Sarvam wins
structurally. The second is the durable one. Whether it is big enough to fund a
frontier lab is a different question, and the answer is probably not yet.

## Finding three: the engineering and the pricing are deliberate

The JarvisLabs challenge cannot be settled from here, and it is worth saying so
plainly: their claim concerns speed and latency measured inside India, and
absolute latencies measured from another continent are worth very little. But
there is a more revealing measurement available than throughput, because it sits
in the billing data where nobody looks: how well each model's cache works.

Token Factory bills cached input at a steep discount, which means the usage
numbers quietly report on the quality of the serving stack. The cache turns out
to be strictly prefix-keyed. Put 128 random characters at the front of an
otherwise identical prompt and the cached share collapses to zero on every model
tested; put the same characters at the end and it stays at 0.97. Prefix matching
runs left to right and stops at the first difference, so a prompt that varies
early pays full price for everything after it.

This has a blunt practical consequence that is worth more to most readers than
anything else in this article. An agent with a long, stable system prompt sits at
the low-cost end of that curve by construction. A retrieval pipeline that pastes its
fetched documents above its instructions sits at the expensive end, and the fix
costs nothing: move the variable part to the bottom.

The number that speaks to JarvisLabs is this one. On identical repeated prompts,
`sarvam-105b` reaches a cached share of 0.997 while `glm5.3-flash` reaches 0.833,
on the same hardware, in the same datacentre, behind the same control plane.
Sixteen points apart. That gap is not pricing and not tokenization; it is the
serving stack working better on the model whose weights its authors also trained.
It does not prove Sarvam is faster than a smaller rival. It does suggest the
advantage is not purely a subsidy, because a subsidy buys GPUs and nobody's
subsidy writes a better cache key.

There is also a trap in the defaults, and it is worth knowing before it costs
somebody an afternoon. `sarvam-105b` reasons before it answers unless instructed
otherwise; reasoning tokens bill as output and draw from the same `max_tokens`
budget as the answer, and they are emitted first. Asked to sort one-line Hindi
customer-support messages into categories — thirty such tasks, three runs each —
the median request produced 2,692 characters of reasoning before answering. At
`max_tokens=300` — the value most OpenAI-shaped client libraries
carry by default — the budget is exhausted before the first visible character and
the response comes back empty. Raising it to 2,000 clears the median. Setting
`reasoning_effort: "none"` drops median time-to-first-token from 2.02 seconds to
0.65, costs roughly a tenth as much, and on this class of work loses nothing
measurable.

The cleanest result here comes from two archived web pages rather than from the
API, because between them they contain an accidental control group.

Sarvam's pricing page from 15 August is archived. Comparing it against December
would ordinarily tell you very little — prices fall across this whole industry,
and a cheaper Sarvam in December proves nothing about Sarvam. But `gemma4` is
served from the same GPUs, the same cache and the same control plane as
`sarvam-105b`. Any efficiency Sarvam gained in those four months applies to both.
So anything that moved one row and not the other is not efficiency. It is a
decision.

| Blended ₹ per million tokens | 15 Aug | 9 Dec | Change |
|---|---:|---:|---:|
| `sarvam-105b` | 40.26 | 13.75 | −65.8% |
| `gemma4` | 50.33 | 48.75 | −3.1% |
| `glm5.2` → `glm5.3` | 24.75 | 23.99 | −3.1% |

Blended 3:1 input to output, GST excluded. Cached input on `sarvam-105b` fell
from ₹10.98 to ₹0.25, a cut of 97.7%.

One row moved by two-thirds and the other two moved by three percent. Sarvam is
not passing along a fleet-wide efficiency gain; it is buying market share on its
own model and holding the line on everyone else's. The arithmetic even reconciles
with their public statement: ₹40.26 in August is $0.447 at ₹90 to the dollar, and
Sarvam's November announcement says the blended price fell from $0.44 to $0.15.
December's list gives $0.153.

This result needs no instrumentation and makes no assumptions about anyone's
network or prompts, which is why it is the most robust number in the article. The
caveat is equally simple: these are introductory rates that expire at the end of
2026, so this is a customer-acquisition price and not yet a demonstrated cost
floor.

## Finding four: the model is the weakest part of the platform

This is the question the whole argument turns on, and there is no obvious reason
an efficient tokenizer should make a model smarter.

[Global-MMLU](https://huggingface.co/datasets/CohereLabs/Global-MMLU) is the professionally translated release of MMLU, which means the
same question exists in English, Hindi and Telugu with the same four options and
the same correct answer. That makes a clean experiment possible: hold the content
fixed, vary only the language, and give every model on the platform identical
treatment. I sampled 114 questions stratified across all 57 subjects, ran them
zero-shot at temperature 0, shuffled the arms so no model inherited another's
warm cache, and re-derived every score from the stored replies with a unit-tested
extractor rather than trusting the runner. Of 1,710 graded replies, the
re-scoring disagreed with the runner exactly once.

| Accuracy, n=114 per cell | English | Hindi | Telugu |
|---|---:|---:|---:|
| `deepseekv4.1-flash` | **94.7** | **88.6** | **92.1** |
| `glm5.3-flash` | 92.1 | 87.7 | 86.8 |
| `gemma4` | 89.5 | 86.0 | 86.8 |
| `sarvam-105b`, reasoning on | 88.6 | 83.3 | 83.3 |
| `sarvam-105b`, reasoning off | 77.2 | 76.3 | 71.9 |

Two things to take from that table, in order of how much they matter.

The first is good news for Sarvam, and it is the narrower of the two. Their
reported MMLU score is 90.6. I measured 88.6 in English, with a 95% confidence
interval of 81.5 to 93.2 — so their published number sits comfortably inside what
an outsider gets on a different protocol. On this benchmark, the self-reported
figure replicates. That is not nothing, given that the loudest criticism of
India's sovereign models is that nobody has checked their homework.

The second is harder. Sarvam's model is the least accurate of the four
production-grade arms, in all three languages, including the two Indian ones. It
trails DeepSeek V4.1 Flash by 6.1 points in English, 5.3 in Hindi and 8.8 in
Telugu — and Telugu is one of the two languages where Sarvam's tokenizer
decisively beats everyone's. The efficiency does not come with accuracy attached.
At this sample size almost none of those gaps survives correction for multiple
comparisons; the Telugu gap against DeepSeek comes closest and still misses, at
an adjusted p of 0.064. The data supports "Sarvam is not ahead on accuracy,"
not "Sarvam is behind by precisely 5.3 points."

Only one comparison in the whole run is unambiguously significant, and it is
about configuration rather than ranking. Turning reasoning on is worth 11.4
points in English and 11.4 in Telugu, both at an adjusted p of 0.012. If you are
using this model and you have left reasoning off to save money, you are giving up
real accuracy.

Which brings us to what it costs to be right, because that is the number a buyer
actually spends, and it is where the tokenizer finally shows up.

| ₹ per correct answer | English | Hindi | Telugu |
|---|---:|---:|---:|
| `sarvam-105b`, reasoning off | 0.0043 | **0.0035** | **0.0035** |
| `glm5.3-flash` | **0.0040** | 0.0114 | 0.0154 |
| `gemma4` | 0.0194 | 0.0224 | 0.0240 |
| `deepseekv4.1-flash-1017` | 0.0405 | 0.0633 | 0.0757 |
| `sarvam-105b`, reasoning on | 0.0441 | 0.0605 | 0.0539 |

Measured tokens at list prices, cached input credited at its own rate.

Look at where the cheapest cell sits in each column. In English it is GLM-5.3
Flash, and Sarvam is a whisker behind. In Hindi and Telugu it is Sarvam, by a
factor of 3.3 against GLM and 18 against DeepSeek. The tokenizer advantage is
real money, and it is specifically an Indian-language advantage — exactly the
shape the fertility measurements predicted, arrived at by a completely different
route. You can see the mechanism in the input counts: a Telugu question costs
Sarvam 172 input tokens and costs GLM 688.

And the most expensive row in the table is Sarvam with reasoning turned on. It
emits 1,983 output tokens to answer a four-way multiple-choice question in Hindi,
against 77 with reasoning off and 104 for GLM — an average of 7,017 characters of
deliberation per question, with nine replies hitting a 6,000-token ceiling before
finishing. Reasoning buys 7 points of Hindi accuracy for 17 times the cost.

Put those two tables together and you get the sharpest result in this whole
exercise. Rank every arm by accuracy and by cost per correct answer, and ask which
ones are not beaten on both counts at once — the efficient frontier, in other
words.

In Hindi and Telugu, Sarvam with reasoning off is on it, holding the low-cost end
alone: nothing on the platform returns a correct Indian-language answer for less
money. DeepSeek V4.1 Flash is on it too, holding the accurate end. GLM-5.3 Flash
sits between them. Gemma 4 is off it entirely, beaten by GLM on both price and
accuracy.

And Sarvam with reasoning on is off it in all three languages, beaten on both
counts simultaneously by Gemma and by GLM everywhere, and by DeepSeek in English
as well. In the configuration its own published benchmark scores are produced
with, its model is less accurate and more expensive than models it resells to its
own customers.

So the honest version of the sentence an enterprise would say is this. If you
want the most accurate Indian-language answer, buy DeepSeek — which Sarvam will
gladly sell you, at a margin. If you want the lowest cost per correct
Indian-language answer, buy Sarvam, turn reasoning off, and accept between
eleven and twenty points less accuracy for between a third and a twentieth of the
cost. There is a real and defensible business in that second sentence. It is not
yet the business of
owning the frontier.

## The two places Sarvam is not a price-taker

Finding one leaves the serving business looking thin. If the price of a rented
model is set by its owner and matched by everyone, a reseller's margin is
whatever it can shave off its own cost of goods, and the sovereign-AI objection
lands: this is a distribution business dressed as a strategic one.

The rest of Sarvam's price list says that is not the whole plan. Two lines on it
have no reference price to match, and they are the two worth watching.

**Voice is not sold by the token.** Speech to text is ₹0.49 a minute. Bulbul V4
Flash text to speech is ₹2.00 per thousand characters. Voice Agents is ₹3.50 a
minute, and the page is explicit that the rate is end to end with the models
included, so there is no separate token charge at all.

That last detail is the strategically interesting one, and it is easy to read
past. A customer buying a voice agent by the minute never sees a token price,
cannot look up what the underlying model costs on Together, and has nothing to
comparison-shop. The pricing unit itself removes the discipline that makes
Finding one true. Meanwhile the tokenizer advantage does not disappear — it stops
being a discount Sarvam passes to the customer and becomes margin Sarvam keeps,
because the customer is billed for a minute of speech regardless of how many
tokens that minute cost to serve.

The revenue density is on a different scale too. One minute of Voice Agents earns
Sarvam what 140,000 output tokens of Sarvam 105B would earn it. A one-minute
spoken exchange does not consume anything close to that. Speech recognition and
synthesis are real compute and the comparison is revenue rather than margin, but
no amount of inference cost closes a gap of that order.

And there is no open-weight substitute waiting to collapse the price. The reason
text inference is a commodity is that excellent open models keep arriving and
every provider can host them the same afternoon. Nobody is publishing a strong
open Odia text-to-speech model for a reseller to undercut Sarvam with. None of
the four providers compared earlier publishes a price for Indian-language speech
at all, in either direction, which is why there was no reference price to compute.

**The second is jurisdiction, and it is narrower than the word "sovereignty"
implies.** The intuitive version of the moat — Indian companies will pay to keep
their data safe — does not survive contact with the comparators' own pages.
Fireworks advertises "zero data retention by default" on its pricing page and its
documentation says prompts and generations are not logged for open models without
opt-in. DeepInfra tags its model pages zero-retention. Together offers zero
retention as a setting, though it applies only from the moment it is switched on.
Privacy is available from American providers and is not something Sarvam can sell
as a differentiator.

What those providers cannot offer is Indian jurisdiction: inference that happens
on Indian soil, under Indian law, auditable against DPDP obligations and the
sectoral localisation rules that already bind banks and insurers. That is not a
preference, it is a procurement requirement, and it is the one thing on Sarvam's
list that no amount of discounting from Oregon can match. It is also why the
subsidised GPUs matter commercially rather than symbolically.

Which makes one absence conspicuous. Fireworks and DeepInfra state their data
posture on the same page as their prices. Sarvam's price list says nothing about
retention, residency or audit — I did not audit its separate policy pages, but on
the page where it sells, its single defensible differentiator goes unmentioned.

## So which parts of the wheel are turning

Set the five stages out in order and a convenient property emerges: four of them
leave fingerprints an outsider can check from a laptop.

**Paid, continuous, varied demand.** Turning. Fourteen models on the pricing page
and external customers paying list rates, which is the stage Krutrim never
reached and the reason it is the cautionary twin to this story rather than a
parallel.

**Revenue deployed deliberately rather than passively.** Turning, and the
archived price pages prove it. A company drifting into reselling does not cut its
own model's blended price by two-thirds while holding Gemma's and GLM's at three
percent. That asymmetry is a strategy with a budget behind it.

**Serving engineering that compounds on your own model.** Turning. The cache
result is the cleanest evidence in the project: 0.997 against 0.833 on the same
hardware. The stack is measurably better at running Sarvam's weights than at
running imported ones, which is what you would expect when the people who wrote
the kernels also trained the model, and is not something a GPU subsidy buys.

**Production traffic in Indian languages feeding the next training set.** Cannot
be verified from outside. Every argument for this stage is an argument from
plausibility: the traffic exists, Sarvam can see it, no open corpus contains it.
Whether any of it reaches a training mixture is invisible to every outside
observer, which makes it the stage where the public interest in disclosure is
highest.

**A better model, which wins more traffic.** Not turning yet, and the accuracy table
above is where that shows up. This is the stage the whole mechanism exists
to reach.

So the honest scorecard is three stages demonstrably turning, one unverifiable
from outside, and the one that matters most not yet. That is a considerably
better position than the critics allow and a considerably worse one than the
launch material implies.

Think about what it takes to build a frontier industry in a country whose basic
inputs are imported. You need electricity and you need roads, and in this
industry those are GPUs and the engineering frameworks that drive them. Without
them nothing scales, neither training nor inference, and a lab that has to rent
foreign capacity is building on someone else's grid at someone else's price.

So you buy the grid. India did, on Sarvam's behalf: 4,096 H100s. And here the
problem becomes interesting, because a power station with one customer is the
worst business in the world. Training runs are bursty — months of preparation,
weeks of saturation, then silence while the researchers argue about what went
wrong. In the silence, the meter still runs. You carry the full establishment
cost of the fleet with nobody paying for it, which is how you end up explaining
to a ministry why the national GPUs are idle.

Worse, and less obvious: a single workload teaches you a single workload. You
cannot discover what your stack is bad at if only one thing ever runs on it.

Selling eleven models you did not train solves three problems that cannot be
solved separately. It amortises the fleet against paid, continuous, varied demand
instead of leaving it dark between runs. It generates Indian-language production
traffic — the actual queries that actual Indian businesses send, which exists in
no scraped corpus and cannot be bought. And it forces the unglamorous work of
kernels, numerics, scheduling and failure handling to happen against real load,
using somebody else's model as the crash-test dummy rather than the one your
institutional credibility rests on.

That the design anticipated this shows up in the shape of the model itself. 105
billion is a peculiar number, and it stops being peculiar when you notice that at
NVFP4 precision the weights come to roughly 53 GB against a B200's 180 GB of
memory, which leaves comfortable room for the KV cache on a single accelerator.
A model sized to fit one GPU is a model designed by people thinking about what it
would cost to serve.

And the strategy has a cautionary twin, which is the most useful thing in this
story for anyone deciding whether to believe it.

Ola's Krutrim ran this exact play and it did not work. It put DeepSeek R1 on its
cloud on 31 January 2025 — eleven days after R1 appeared, four days before
open-sourcing its own flagship — and added Llama 4 that April. Serve the world's
models, sell the Indian cloud: the same sentence you could write about Token
Factory.

The difference was never the strategy. It was that roughly 90% of Krutrim's FY25
revenue came from inside the Ola group, and as of January 2026 it had no
significant external customers, which means the fleet was being paid for by its
own parent, which is an internal transfer rather than a flywheel. Its own flagship
was 12B; its own paper reported about 33% hallucination on factual questions, and
the model card conceded the size "left a lot to be desired." Headcount went from
550-plus in August 2025 to roughly 150 by March 2026 to somewhere between 20 and
30 after that July. The foundation model and chip programmes were paused in late
2025. Public reporting stops in July 2026, so that is where the record ends
rather than at today.

Three things separate Sarvam from that: a model of its own that is worth serving,
external customers paying list prices, and a cost advantage in the smaller Indian
languages that imported models have no incentive to copy. Krutrim had the
strategy and none of the three.
The strategy was never the hard part.

## What does not follow automatically

A flywheel explains why the serving business is rational. It does not explain how the
hard part gets done, and the gap between the two is where this story will
actually be decided. Three stages turning is a platform business. It is not a
frontier lab, and nothing about running a good inference service produces one
automatically.

Six things still have to happen, and none of them is a consequence of the first
three.

**A second training run, on materially more compute.** This is the one that
cannot be substituted. Inference and training share more than the critics allow —
the same CUDA kernels, the same FP8 and NVFP4 numerics, the same fleet
reliability, failure handling and scheduling discipline, plus hard-won knowledge
of what real traffic looks like. All of that transfers. What does not transfer is
the part that destroys large training runs. Serving a 105B model is bound by
memory bandwidth and request scheduling and barely touches the interconnect
between GPUs; a run across a thousand or more accelerators lives or dies on
collective communication across exactly that fabric. A loss spike seventy percent
through the schedule, a straggler node halving throughput, recovery from a
checkpoint four hours stale — none of these occur during inference. Neither does
designing a data mixture or building reinforcement-learning environments. Sarvam
has done one twelve-trillion-token run. A year of uptime is not a rehearsal for
the second.

**Agentic competence, measured by somebody else.** Sarvam's weakest public result
is 1.5% on Terminal-Bench Hard against GLM-4.5-Air's 20.5%, and long-horizon
agentic work is what enterprises are actually buying. Short-answer knowledge
benchmarks, where Sarvam is genuinely competitive, are no longer what the market
is purchasing.

**A reasoning configuration that is not self-defeating.** Emitting 1,983 output
tokens to answer a four-way multiple-choice question is not a research problem,
it is a product defect, and it is the direct cause of the Pareto result above:
the model's best-accuracy mode is beaten on both price and accuracy by three
models on the same platform. An adaptive effort setting, or a reasoning budget
that scales with question difficulty, would move Sarvam onto the frontier in the
configuration it actually advertises. This is the most fixable item on the list.

**Parity on everything that is not price.** Cost parity on a rented model is
settled, to the cent. The rest of it is not, and this exercise could not settle
it: a same-model latency comparison needs paid accounts on four foreign
platforms. Time to first token, sustained throughput under concurrency, error
rates at load, and whether a quoted rate is honoured or quietly rationed are what
an enterprise is actually buying, and on a commodity model they are the only
things left to compete on. Fireworks states outright that its cheapest tier
returns 429s under load, which means a list price and a served experience are
different products — and nobody has checked which one Sarvam sells. JarvisLabs,
an Indian competitor that launched its own token factory about two months
earlier, published a three-model comparison claiming parity or better on speed
and latency. That is a claim worth replicating rather than repeating.

There is a structural tell in the price list itself. Sarvam's voice products have
four tiers — pay as you go, Pro, Growth, Business — and its speech rates fall
about 22% from the first to the last. The LLM table has one price per model and
no tiers at all. An enterprise that wants to commit volume on text in exchange
for a rate has nothing to sign, which is a strange gap in a business whose whole
thesis is paid traffic at scale.

**Evidence that the traffic is becoming training data.** The fourth stage of the
wheel is the one no outsider can verify, and it is also the one the public has
the clearest interest in. Sarvam does not have to publish customer data to
address this; it could publish the shape of it — language distribution, task
mix, how much is being retained and under what consent terms. Without that, the
strongest argument for Token Factory's strategic value remains an argument from
plausibility.

**Adoption, which is a separate problem from capability.** Sarvam-M drew 334
Hugging Face downloads in its first two days and BharatGen's Param-1 drew twelve
on AIKosh. A model nobody runs feeds nothing back into the wheel, however good
it is. Open weights plus a cheap endpoint is a necessary condition for adoption
and demonstrably not a sufficient one.

Two clocks are running against all of this. The licences underneath Token Factory
are tightening: GLM-5.3 left MIT in August 2026 for terms requiring security
review of large serving operators, and Kimi K3 now requires negotiation above
$20M of revenue in any twelve months. The economics are thinning too. Open
weights reached roughly 78% of tokens on OpenRouter by late November 2026 but
about a quarter of spend; in enterprise it is 19% of tokens and 4% of spend, down
from 6%, and blended price per million paid tokens fell roughly 84% across the
year. A volume business with a shrinking revenue share, resting on licences its
suppliers are revising, can fund a model lab for several years. It cannot become
one.

And there is a specific way to check whether the pricing advantage was real. The
introductory rates on `sarvam-105b` expire at the end of 2026. If Indic pricing
drifts back toward the Gemma line through 2027, the low rates were customer
acquisition rather than a structural advantage being passed on, and the most
interesting number here was a promotion. The cached input rate is the one to
watch: ₹0.25 is the aggressive figure.

But I do not think that is the way to bet, and the reason is the Odia column.

Nobody builds a tokenizer that is twice as efficient as Google's on Odia because
it closes enterprise deals. There is no Odia market worth the engineering. You do
it because you have decided that the 1.4 billion people whose languages are
mostly absent from the internet's training data are the point rather than a
marketing slogan — and then, having built the thing, you discover you need a
business that can pay for the GPUs it runs on. Token Factory is that business.
The Chinese models in the catalogue are not a confession. They are the rent.

What the public bought, as far as I can measure it, is a company with a real
structural advantage on Indian languages, a serving stack that beats imported
models on its own hardware, a deliberate and well-funded price war aimed at
owning Indic inference, and a model that is honest about its benchmark scores
while not yet being the best model on its own shelf. That last clause is the
whole problem in miniature. Sarvam has built the most cost-effective
Indian-language inference in the world and has not yet built the most capable
model to run on it. The first was the hard engineering. The second is the hard research, and
it is still ahead of them.

So, to the question in the title. A distraction would be a company spending a
public subsidy on somebody else's roadmap. This is closer to the inverse: a
company that solved the cost of Indian-language inference first, and then built a
business capable of paying for the next attempt at the part it has not solved. On
the evidence I can gather, Token Factory is the right step.

But the catalogue is not the business, and reading it as one is what both sides of
the argument have got wrong. The six Chinese models are priced at a number Sarvam
does not control and earns no defensible margin on; they are a shop window and a
load generator, and the critics are right that there is no sovereignty in them.
The business sits in four places the argument has not been about: the one model
Sarvam owns, the languages no foreign lab has a reason to optimise for, voice
sold by the minute rather than the token, and inference that happens under Indian
law. Judge the strategy on those.

It is also only a step, and the easier of the two. Serving teaches you kernels,
caches and scheduling, and it will not teach you what breaks a run across a
thousand GPUs. Sarvam has done that once. The 1.4 billion people this was
undertaken for will judge it on the second run, not on the catalogue.

---

## How this was measured

Everything here is reproducible, and the code, the raw records and an audit of
the harness's own defects are in the repository.

**Tokenizer fertility, offline.** The published `tokenizer.json` for Sarvam 105B,
Gemma 3 27B, Qwen3 32B, DeepSeek V3.1 and GLM-4.5-Air, run with the `tokenizers`
library over FLORES-200 devtest: 1,012 professionally translated sentences in
each of 13 languages, 13,156 sentences, no special tokens. For the four
comparators these are the nearest public tokenizer rather than the exact revision
Token Factory serves, and that matters — the served `qwen38-27b` handles Hindi far
better than public Qwen3 32B does, so the offline table understates it. Sarvam's
file is the served model's own.

**Served tokens, prices, cache and latency.** Direct calls to `api.sarvam.ai/v2`,
temperature 0, one request at a time, on 9 and 11 December 2026. Fifty FLORES
sentences per language per model, aggregated only over sentences every model
returned — rate limits left some cells short, and summing unequal subsets at one
point made Gemma look cheaper than a model that is identically priced per
sentence. Prices read from the pricing page on 9 December, GST excluded,
converted at ₹90 to the dollar; August prices from the Internet Archive capture
of 15 August 2026. Reasoning tokens bill as output, which the pricing page states.

**Accuracy.** Global-MMLU, the professionally translated release of MMLU, sampled
across all 57 subjects with the same item set in every language so that content
is held constant and only language varies. Zero-shot, temperature 0, a fixed
instruction to answer with a single letter, arms shuffled per request so no model
inherits another's warm cache. Scores are re-derived from the stored replies by a
unit-tested extractor rather than trusted from the runner. This is not the 5-shot
protocol behind most published MMLU numbers, so the absolute values are not
directly comparable to Sarvam's reported 90.6 — but every model receives
identical treatment, so comparisons between models and between languages hold.
Intervals are Wilson score intervals; paired comparisons use the exact McNemar
test with Holm–Bonferroni correction within each family.

**Cross-provider prices.** Every figure is from the provider's own pricing page
on 11 December 2026 — Sarvam, Together, Fireworks, Novita and DeepInfra — with
the source URL for each recorded in the repository. Aggregator and vendor-blog
summaries were discarded after they disagreed with the primary pages, in one case
by a factor of two. Models are matched on their full build strings, including
build suffixes. No December 2026 USD/INR rate could be established from a dated
source — converters disagreed across a ₹84.6 to ₹96.5 band — so nothing is
converted at an assumed rate; the analysis computes the rate implied by Sarvam's
own list instead, and the ₹90 used for display is that implied figure rather than
a market one. A reference price is reported only where a strict majority of
providers quote the same number, so the larger GLM-5.3, where they do not, is
reported as having no market price.

**Limits.** The harness has its own audit log in the repository, listing the
defects found in it and what was rerun as a result. A price correction belongs
here too: an earlier version of this piece priced DeepSeek V4.1 Flash 1017 at
₹14/₹55 per million tokens against a published ₹25/₹105, which understated its
cost per correct answer by about a factor of 1.9. The frontier membership did not
change; the DeepSeek figures did. Every arm runs on Sarvam's own infrastructure,
so the comparison against Together, Fireworks, Novita and DeepInfra is of
published prices only — no request was sent to any of them, nothing here measures
their latency or throughput, and nothing here adjudicates the JarvisLabs
comparison. Serving precision is not published by Sarvam, so two providers
quoting one model name may not be serving the same artefact. My client was not in
an Indian datacentre, so only paired within-run latency differences mean
anything. The Krutrim record stops in July 2026 because public reporting does.
Total spend across all runs, ₹123.

Corrections are welcome, and the 5-shot rerun is the obvious next thing — the
harness supports it.

## Sources

- Sarvam AI, [Open-sourcing Sarvam 30B & 105B models](https://www.sarvam.ai/blogs/sarvam-30b-105b) — training from scratch, 12T tokens, IndiaAI compute, tokenizer claims, benchmark table
- Sarvam AI, [Sarvam-105B-1711](https://www.sarvam.ai/blogs/sarvam-105b-1711) — 160K context extension, serving figures
- Mohit Pandey, [Sarvam's Token Factory Sparks India's Sovereign AI Debate, Again](https://analyticsindiamag.com/ai-features/sarvams-token-factory-sparks-indias-sovereign-ai-debate-again), Analytics India Magazine, 18 Nov 2026 — six-of-eight catalogue, ₹98.68 crore subsidy, Sarvam-M's 334 downloads, Deedy Das and Hemant Mohapatra quotes, the JarvisLabs comparison
- AIM Research, [The Indic Token Tax](https://analyticsindiamag.com/ai-news/aim-research-publishes-indic-token-tax-benchmark) — 19 tokenizer families across 12 Indian languages; the benchmark that places BharatGen and Chariot ahead of Sarvam
- Janakiram MSV, [India Can Train A Sovereign Model But Still Cannot Prove It Works](https://www.forbes.com/sites/janakirammsv/2026/03/07/india-can-train-a-sovereign-model-but-still-cannot-prove-it-works/), Forbes, 7 Mar 2026
- Janakiram MSV, [India's Sovereign AI Trap](https://www.forbes.com/sites/janakirammsv/2026/02/23/indias-sovereign-ai-trap-national-pride-meets-developer-pragmatism/), Forbes, 23 Feb 2026
- [Artificial Analysis: Sarvam 105B](https://artificialanalysis.ai/models/sarvam-105b) — Intelligence Index, Terminal-Bench Hard, AA-Omniscience
- [FLORES-200](https://github.com/facebookresearch/flores/tree/main/flores200) — the parallel corpus behind every fertility number here
- [Global-MMLU](https://huggingface.co/datasets/CohereLabs/Global-MMLU) — the translated MMLU release behind the accuracy table
- [sarvamai/sarvam-105b](https://huggingface.co/sarvamai/sarvam-105b) and [google/gemma-3-27b-it](https://huggingface.co/google/gemma-3-27b-it) — the tokenizer files compared above
- [The Indic Token Tax in 2026](https://arxiv.org/abs/2611.13058) — independent academic treatment of the same tokenizer disparity
- Provider rate cards, all read 11 December 2026: [Sarvam](https://www.sarvam.ai/pricing) and [Sarvam Voice Agents](https://www.sarvam.ai/products/voice-agents/pricing), [Together](https://www.together.ai/pricing), [Fireworks](https://fireworks.ai/pricing) and its [serverless price list](https://docs.fireworks.ai/serverless/pricing), [Novita](https://novita.ai/pricing), [DeepInfra](https://deepinfra.com/pricing)
- Data-retention posture, same date: [Fireworks data handling](https://docs.fireworks.ai/guides/security_compliance/data_handling), [Together privacy policy](https://www.together.ai/privacy)
