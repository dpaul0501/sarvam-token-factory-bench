# Sarvam's Token Factory: Distraction or the Right Step?

### India handed Sarvam 4,096 GPUs and the expectations of 1.4 billion people. Then Sarvam opened a shop selling Chinese models. Three weeks, 4,600 requests and ₹123 later, here is what the platform actually measures like — and what it says about where the foundation model went.

In 2024 the IndiaAI Mission had to answer a question no amount of money makes
easy: who gets to build the country's own foundation model? Four companies were
chosen. Sarvam AI, a Bengaluru startup then barely a year old, received a
₹98.68 crore subsidy for 4,096 NVIDIA H100 GPUs, and with it something harder to
account for — the expectation that a country of 1.4 billion people would
eventually have a frontier model it could call its own, trained on its own
languages, running on its own soil.

In March 2026 Sarvam delivered on the literal part. [Sarvam 105B](https://www.sarvam.ai/blogs/sarvam-30b-105b) is a
Mixture-of-Experts reasoning model trained from scratch on 12 trillion tokens,
with the training "conducted entirely in India on compute provided under the
IndiaAI mission," and the weights published for anyone to download. Whatever else
is arguable, that is a foundation model, built here, given away.

Then, on 16 November, Sarvam launched Token Factory — an inference platform
serving models through a single OpenAI-compatible endpoint, all of them running
on Indian GPUs. Of the eight models available at launch, six came from Chinese
labs and exactly one was Sarvam's own.

You can see why that landed badly. A company funded to build India's model had
opened a storefront for everybody else's. [Analytics India Magazine captured the
mood in its headline three days later](https://analyticsindiamag.com/ai-features/sarvams-token-factory-sparks-indias-sovereign-ai-debate-again): Sarvam's Token Factory had sparked
India's sovereign AI debate, again. And the complaint was sharper than mere
optics, because it came with history attached and with an uncomfortable question
underneath: if a publicly subsidised champion ends up reselling DeepSeek, what
exactly did the public buy?

Rather than weigh the arguments, I measured the platform. Over three weeks I sent
about 4,600 requests through Token Factory's billing path, pulled
the published tokenizer files for five model families and ran them over a
standard parallel corpus of 13,156 sentences, recovered four months of pricing
from the Internet Archive, and ran an independent accuracy pass on translated
MMLU. Total spend, ₹123.

Four things came out of it, and they do not all point the same way.

The first is that Sarvam's cost advantage on Indian languages is real,
structural, and much larger than its price list suggests. A million characters of
Hindi costs ₹2.65 on Sarvam's own model and ₹12.07 on GLM-5.3 Flash sitting on
the same hardware — not because the rate card differs by much, but because the
same sentence becomes 3.4 times as many tokens. In Odia the ratio reaches
eleven to one.

The second is that this advantage comes from a tokenizer Sarvam trained itself,
which is not what a quick test suggests. Checked casually, Sarvam and Google's
Gemma look identical and the obvious conclusion is that Sarvam borrowed it.
Checked against the tokenizer files and a full corpus, they separate exactly
where Sarvam said they would.

The third is that the serving engineering is genuinely Sarvam's, and it shows up
in a number nobody advertises: on identical prompts their own model reaches a
97% cache hit where an imported one manages 83%, on the same machines.

The fourth complicates the story rather than resolving it. Sarvam's own MMLU
score replicates almost exactly when an outsider runs it, which is more than the
sceptics expect. But on identical questions its model is the least accurate of
the four production-grade models on its own platform, including in Hindi and
Telugu. What Sarvam owns is not accuracy. It is the low-cost end of the
accuracy-versus-cost frontier, and in Indian languages it owns that end by a
factor of three to nine.

Put together, those four point at one answer, and it is the reason this piece is
not a verdict on a product launch. A frontier lab is not a model; it is a
flywheel. Compute has to be paid for continuously, serving that compute teaches
you the engineering, the engineering makes your model cheaper to run, cheaper
running wins traffic, traffic pays for the next training run and tells you what
to train on. Every lab that has reached the frontier is standing on some version
of that wheel. The uncomfortable fact about India's position is that nobody had
built the first turn of it, and you cannot start a flywheel at the top.

Token Factory is that first turn. It is not what a foundation-model company does
instead of building models; it is what one builds so that the GPUs stay busy, the
engineers stay employed and the traffic stays measurable in the years between
training runs. The question worth asking is therefore not whether serving Chinese
models is embarrassing. It is which parts of that wheel are actually turning, and
which are not. That is a measurable question, which is the rest of this piece.

## The case against Sarvam, made properly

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

## Where the cost advantage actually comes from

Start with the piece of this that almost nobody outside the field thinks about,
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

## What that is worth in rupees

A token advantage only matters if it survives contact with a price list, so I
sent the FLORES sentences through Token Factory itself — the same fifty sentences
per language to every model, so that the comparison is paired rather than
averaged across different samples — and converted the result into the only unit
a buyer cares about: what it costs to process a million characters of real text.

| ₹ per million characters of input | `sarvam-105b` | `glm5.3-flash` | `deepseekv4.1-flash` | `qwen38-27b` | `gemma4` |
|---|---:|---:|---:|---:|---:|
| English | 2.07 | 2.78 | 2.89 | 3.77 | 7.26 |
| Hindi | 2.65 | 12.07 | 8.04 | 7.52 | 9.29 |
| Tamil | 2.62 | 18.08 | 7.63 | 8.39 | 9.17 |
| Telugu | 2.87 | 22.56 | 10.64 | 10.53 | 12.49 |
| Odia | 2.96 | 33.40 | 15.40 | 14.42 | 24.68 |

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

## The engineering nobody puts on a slide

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
the median request produced 2,692 characters of reasoning before answering. At `max_tokens=300` — the value most OpenAI-shaped client libraries
carry by default — the budget is exhausted before the first visible character and
the response comes back empty. Raising it to 2,000 clears the median. Setting
`reasoning_effort: "none"` drops median time-to-first-token from 2.02 seconds to
0.65, costs roughly a tenth as much, and on this class of work loses nothing
measurable.

## The control group hiding in the Internet Archive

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

## Whether cost-effective tokens produce correct answers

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
| `deepseekv4.1-flash` | 0.0214 | 0.0335 | 0.0400 |
| `sarvam-105b`, reasoning on | 0.0441 | 0.0605 | 0.0539 |

Measured tokens at list prices, cached input credited at its own rate.

Look at where the cheapest cell sits in each column. In English it is GLM-5.3
Flash, and Sarvam is a whisker behind. In Hindi and Telugu it is Sarvam, by a
factor of 3.3 against GLM and 9.6 against DeepSeek. The tokenizer advantage is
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
counts simultaneously by Gemma, by GLM and by DeepSeek. In the configuration its own
published benchmark scores are produced with, its model is less accurate and more
expensive than three models it resells to its own customers.

So the honest version of the sentence an enterprise would say is this. If you
want the most accurate Indian-language answer, buy DeepSeek — which Sarvam will
gladly sell you, at a margin. If you want the lowest cost per correct
Indian-language answer, buy Sarvam, turn reasoning off, and accept roughly eleven
points less accuracy for between a third and a ninth of the cost. There is a real and
defensible business in that second sentence. It is not yet the business of
owning the frontier.

## Which parts of the wheel are turning

Now the argument the measurements have earned the right to make.

The flywheel has five stages, and the useful thing about stating it that way is
that four of them leave fingerprints an outsider can check from a laptop. Taking
them in order:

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
own parent — an accounting entry wearing a flywheel's clothes. Its own flagship
was 12B; its own paper reported about 33% hallucination on factual questions, and
the model card conceded the size "left a lot to be desired." Headcount went from
550-plus in August 2025 to roughly 150 by March 2026 to somewhere between 20 and
30 after that July. The foundation model and chip programmes were paused in late
2025. Public reporting stops in July 2026, so that is where the record ends
rather than at today.

Three things separate Sarvam from that: a model of its own that is worth serving,
external customers paying list prices, and a cost advantage on Indian languages
that imported models cannot copy. Krutrim had the strategy and none of the three.
The strategy was never the hard part.

## What serving will not teach you

The sceptics are right about one specific thing, and it is worth naming precisely
rather than waving at "infra".

Inference and training share more than the critics allow. The same CUDA kernels.
The same FP8 and NVFP4 numerics. The same fleet reliability, the same failure
handling, the same scheduling discipline, and hard-won knowledge of what real
traffic looks like. All of that transfers, and none of it is cheap to acquire.

What does not transfer is the part that actually destroys large training runs.
Serving a 105B model is bound by memory bandwidth and request scheduling, and it
barely touches the interconnect between GPUs. A training run across a thousand
or more accelerators lives or dies on collective communication across exactly
that fabric, and its characteristic disasters — a loss spike at 70% through the
schedule, a straggler node halving throughput, recovering from a checkpoint four
hours stale — simply do not occur during inference. Neither does designing a data
mixture, nor building reinforcement-learning environments. Sarvam has done one
twelve-trillion-token run. A year of serving other people's models does not
substitute for doing the second one.

Two clocks are running against the plan as well. The licences underneath Token
Factory are tightening: GLM-5.3 left MIT in August 2026 for terms that require
security review of large serving operators, and Kimi K3 now requires negotiation
above $20M of revenue in any twelve months. The economics are thinning too. Open
weights accounted for roughly 78% of tokens on OpenRouter by late November 2026
but about a quarter of spend; in enterprise it is 19% of tokens and 4% of
spend, down from 6%. Blended price per million paid tokens fell roughly 84%
across the year.

A business built on those terms is a volume business with a shrinking revenue
share, resting on licences its suppliers are actively revising. It can fund a
model lab for several years. It cannot become one.

## How you would know

The argument here is that Token Factory is a funding and learning mechanism for a
foundation-model programme rather than a drift away from one.
That is a claim about the future, and the only honest way to make one is to say
in advance what would prove it wrong.

Three things, on a clock.

The introductory rates on `sarvam-105b` expire at the end of 2026. If Indic
pricing drifts back toward the Gemma line through 2027, then the low rates
were customer acquisition and not a structural advantage being shared, and the
most interesting number in this article was a promotion. Watch the cached input
rate in particular; ₹0.25 is the aggressive one.

Second, the fabric. Nothing that happens on an inference platform demonstrates
readiness for a large training run, because inference never stresses the
interconnect where those runs break. Only another training run does — one on
materially more compute than the twelve trillion tokens behind this model. Uptime
is not evidence here, and neither is revenue.

Third, agentic quality on somebody else's harness. Sarvam's weakest public result
is 1.5% on Terminal-Bench Hard, and long-horizon agentic competence is precisely
what enterprises are buying in 2027. A second-generation model that closes that
gap, measured by someone who does not work there, would settle this argument in
Sarvam's favour. Another strong MMLU score paired with another poor agentic score
would settle it the other way.

If none of the three has happened by the end of 2027, the critics will have been
right, and the reasonable conclusion will be that India bought an inference
company at foundation-model prices.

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
business capable of paying for the next attempt at the part it has not solved. On the evidence I can gather, Token Factory is the right step.

It is also only a step, and the easier of the two. Serving teaches you kernels,
caches and scheduling, and it will not teach you what breaks a run across a
thousand GPUs. Sarvam has done that once. The 1.4 billion people this was
undertaken for will judge it on the second time, not on the storefront.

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

**Limits.** The harness has its own audit log in the repository, listing the
defects found in it and what was rerun as a result. Every arm runs on Sarvam's
own infrastructure, so nothing here
compares Indian serving against Together, Fireworks or DeepInfra, and nothing
here adjudicates the JarvisLabs comparison. My client was not in an Indian
datacentre, so only paired within-run latency differences mean anything. The
Krutrim record stops in July 2026 because public reporting does. Total spend
across all runs, ₹123.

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
