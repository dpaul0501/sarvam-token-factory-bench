# Sarvam's Token Factory: Distraction or the Right Step?

### The IndiaAI Mission backed Sarvam with 4,096 GPUs to build India's sovereign foundation model. In November Sarvam also became an inference provider, mostly for models it did not train. Was that the right move? Inference is sold at published prices, so part of the answer is already on the internet and the rest can be measured by running the thing: five providers' rate cards, 4,600 requests through Token Factory, 792 agent runs on tool use, code and SQL, 13,156 sentences of tokenizer analysis and an independent accuracy pass.

The same open-weight models run on a dozen platforms at published prices, and a
buyer can move between them in an afternoon. In November, Sarvam AI entered that
business — the Bengaluru company the IndiaAI
Mission selected in 2024 to build India's sovereign foundation model, with
₹98.68 crore of subsidised compute on 4,096 NVIDIA H100 GPUs and a stated
mission: a frontier model trained on India's languages and running on Indian
soil.

Most of the argument since has been about sovereignty: six of the eight models
on Token Factory at launch came from Chinese labs, and the compute was committed
for a model of India's own. Whether serving imported weights honours that mission
turns on judgments no outsider can settle, and this article does not try.

The commercial decision can be settled. Inference is sold at published prices, so
most of what the decision turns on is already on the internet, and the rest can be
measured by running the platform and reading the bill. **This article tries to
answer one question: was becoming an inference provider the right move for
Sarvam?**

A move like that is right if it does one of two things — pay for itself, or build
what Sarvam needs next. So the question splits in two, and everything below
belongs to one half or the other.

**Does the business pay?** Four measurements answer that, and each one forces the
next.

- **On models it did not train, Sarvam matches the world's price exactly and
  cannot beat it.** Divide its rupee rate for GLM-5.3 Flash by the dollar rate
  Together, Fireworks, Novita and DeepInfra all quote, and the implied exchange
  rate is 90.00 in eight cells out of eight. *So where is the margin?*
- **The advantage Sarvam owns is its tokenizer, and it only pays inside its own
  model.** Gemma tokenizes Hindi as efficiently as Sarvam does; from Telugu
  downwards the gap is built into the trained artefact rather than the price
  list. But a tokenizer travels with the model it was trained for, so a buyer
  collects that efficiency only by choosing `sarvam-105b` over GLM or Qwen. *Is
  the model good enough to be chosen?*
- **Not yet, and the gap is widest on the work enterprises automate.** Sarvam's
  self-reported MMLU score replicates under independent testing, but on 44
  tool-calling, code and SQL tasks run through Token Factory its three arms
  finish last, second last and third last — 85.6%, 80.8% and 75.0% against
  GLM-5.3 Flash's 98.5% and DeepSeek V4.1 Flash's 99.2%. *Then is there margin
  anywhere that does not wait on the model being picked?*
- **Yes, in the two lines nobody is arguing about.** Voice is sold by the minute
  with no reference price anywhere to match, and Indian jurisdiction is the one
  thing no American provider can discount its way into. Both are bought whole,
  as products, rather than compared as components — which is exactly why the
  first measurement does not bite on them. *So the business pays, narrowly, on
  two lines out of the whole catalogue.*

**Does it build what Sarvam needs next?** Partly, and not the part that costs
money. Serving teaches kernels, numerics, scheduling and failure handling under
real load, and Sarvam is visibly good at it — a 99.7% cache hit on its own
weights where an imported model reaches 83.3%, on the same hardware. What serving
never touches is the data mixture, the post-training stack, the RL environments
and the ablations that choose them, which is where a second training run is won
and where the money goes. Worse, a fleet earning revenue has a utilisation target,
and experiments are the first thing a utilisation target kills.

Those two answers are the whole article. Several other things turned up along the
way — the harness's own defects, how the reasoning configuration spends its
tokens, what the August price history shows — and they appear below only where
they bear on the decision. The rest is left for somewhere else.

## On rented models there is no price to win on

Sarvam's LLM price list carries five models, four of which it did not train.
Checking each against the providers' own pricing pages — the aggregator
summaries that come up first disagree with the primary pages, sometimes by a
factor of two — produces this.

| USD per 1M tokens, input / output | Sarvam | Together | Fireworks | Novita | DeepInfra |
|---|---:|---:|---:|---:|---:|
| GLM 5.3 | 1.400 / 4.333 | 1.26 / 3.96 | 1.40 / 4.40 | 1.40 / 4.40 | 0.563 / 2.50 |
| GLM 5.3 Flash | 0.150 / 0.500 | 0.15 / 0.50 | 0.15 / 0.50 | 0.15 / 0.50 | 0.15 / 0.50 |
| DeepSeek V4.1 Flash 1017 | 0.278 / 1.167 | 0.30 / 1.20 | 0.30 / 1.20 | 0.30 / 1.20 | 0.098 / 0.294 |

List prices from each provider's own page, 11 December 2026, matched on full
build strings including the `1017` suffix. Sarvam publishes in rupees and is
shown converted at ₹90 to the dollar, for the reason below.

The GLM 5.3 Flash row is the same number five times. Sarvam charges ₹13.50 per
million input tokens and ₹45 per million output; divide by the dollar prices
every other provider quotes and the implied exchange rate is 90.00 in all eight
cells. Against Fireworks and Novita on the larger GLM 5.3 it is 90.0 and 88.6,
and against the DeepSeek build 83.3 and 87.5 — slightly under, a real if modest
discount. Sarvam did not cost out a fleet to arrive at those numbers; it converted a
published price at a round ₹90.

So Sarvam has achieved cost parity on other people's models, to the cent, which
is the condition a serious inference provider has to meet. Beating them is not
available to anyone, because the only quotes below the line are promotions and
spare capacity: DeepInfra's GLM 5.3 carries a flagged 38% discount and its
DeepSeek build 51%, and Fireworks sells the same models at half price on a spot
tier whose documentation says that under heavy load the requests can return
429s. Measured against those, Sarvam is dearer by a factor of 1.9 to 4.0, not
through inefficiency but because it is quoting list where they are quoting a
sale. One caveat cuts against the table's cleanliness: DeepInfra serves its GLM
at four-bit precision, Novita and Together state eight, and Sarvam publishes no
precision at all, so a cheaper quote may simply be a smaller model.

The one line Sarvam sets the price of is its own.

| INR per 1M tokens | Sarvam 105B | GLM 5.3 Flash | ratio |
|---|---:|---:|---:|
| Input | 10.00 | 13.50 | 0.74 |
| Cached input | 0.25 | 2.50 | 0.10 |
| Output | 25.00 | 45.00 | 0.56 |

GLM 5.3 Flash is the cheapest third-party model Sarvam sells, and since its
price is the global reference price, the right-hand column is also Sarvam's
model against the cheapest anyone charges for a comparable rented one. It
undercuts by 26% on input, 44% on output and a factor of ten on cached input —
all before a word of Hindi has been tokenized, which is where the gap stops
being a pricing decision.

## The advantage it owns is in the tokenizer

A tokenizer is the lookup table converting text into the integers a model
reads, and since every commercial API bills per token, one that handles Hindi
clumsily is a tax levied on every request forever. Sarvam claims this as its own
work: its launch post says the tokenizer is "optimized for efficient
tokenization across all 22 scheduled Indian languages" and "significantly more
efficient for low-resource languages such as Odia, Santali, and Manipuri."

The claim is auditable, because Sarvam publishes its tokenizer file and so does
Google. Both are byte-pair encoders with a vocabulary of exactly 262,144 tokens,
and Sarvam's carries Gemma's fingerprints — the same special-token layout, the
same reserved `<unusedN>` slots repurposed for `<think>` and `<tool_call>`. The
learned vocabularies share only 232,757 entries out of roughly 255,500, the
merge rules differ and the token IDs differ, so Sarvam trained its own tokenizer
on Gemma's scaffolding. Running both over
[FLORES-200](https://github.com/facebookresearch/flores/tree/main/flores200) —
1,012 professionally translated sentences per language, the same sentences in
every language, 13,156 in total — shows what that bought.

| Tokens for the same text, relative to Sarvam | Sarvam | Gemma 3 | DeepSeek V3.1 | Qwen3 | GLM-4.5-Air |
|---|---:|---:|---:|---:|---:|
| English | 1.00 | 1.00 | 1.00 | 1.02 | 1.00 |
| Hindi | 1.00 | 1.00 | 2.13 | 3.43 | 3.64 |
| Tamil | 1.00 | 1.00 | 2.08 | 4.24 | 5.22 |
| Telugu | 1.00 | 1.22 | 2.57 | 4.90 | 5.72 |
| Punjabi | 1.00 | 1.73 | 2.86 | 4.76 | 5.05 |
| Odia | 1.00 | 2.45 | 3.86 | 6.90 | 8.69 |

English lands within 2% across all five, which is the control confirming the
method measures tokenizers rather than sentence lengths. Against the Chinese
models Sarvam wins everywhere in Indic. Against Gemma it ties on Hindi, Marathi,
Tamil and Urdu, and only separates as the languages get smaller: Telugu 1.22,
Punjabi 1.73, Odia 2.45. That is exactly the claim Sarvam made — not "better at
Indian languages," which would be marketing, but "significantly more efficient
for low-resource languages such as Odia," which is falsifiable and holds.

Billed through the live API, the same shape appears in rupees.

| ₹ per million characters of input | `sarvam-105b` | `glm5.3-flash` | `deepseekv4.1-flash-1017` | `qwen38-27b` | `gemma4` |
|---|---:|---:|---:|---:|---:|
| English | 2.07 | 2.78 | 5.16 | 3.77 | 7.26 |
| Hindi | 2.65 | 12.07 | 14.36 | 7.52 | 9.29 |
| Telugu | 2.87 | 22.56 | 19.00 | 10.53 | 12.49 |
| Odia | 2.96 | 33.40 | 27.49 | 14.42 | 24.68 |

Prices are a decision, reversible next quarter by anyone with a balance sheet.
Fertility is baked into a trained artefact, and a competitor who halves its rate
still needs 3.4 times as many tokens to carry a Hindi sentence and 8.4 times to
carry Odia. The two methods agree: the tokenizer files put Sarvam ahead of Gemma by 1.22x
on Telugu and 2.45x on Odia, and the metered API says 1.24x and 2.38x.

Sarvam does not, however, have India's best Indic tokenizer —
[AIM Research's Indic Token Tax benchmark](https://analyticsindiamag.com/ai-news/aim-research-publishes-indic-token-tax-benchmark)
puts Sarvam at 1.39 times its English rate against BharatGen's Param-1 at 1.18
and Chariot's Indic Shift at 1.17. It has the best one available to rent, which
is the claim that pays. And Hindi is not defensible ground:
Gemma ties there, every frontier lab trains on it, and two models Sarvam resells
answer Hindi questions more accurately than Sarvam's own. The languages where
Sarvam is alone are the ones no foreign lab has a reason to serve — Telugu,
Punjabi, Odia, and below them Santali and Manipuri. That is a real moat around a
small market, and whether it is big enough to fund a frontier lab is an open
question.

There is a gate in front of it. A tokenizer is part of the model it was trained
for: GLM's tokens are GLM's, and nothing Sarvam learned about Odia morphology
makes GLM cheaper to run. A buyer collects the Odia advantage by sending Odia
traffic to `sarvam-105b` and no other way. Efficiency is a reason to prefer that
model; it is never a reason to accept it. Everything the tokenizer earns
therefore sits behind one question about the model itself.

## The model is the weakest part of the platform

Benchmarks are mostly English, which cannot show whether a model that tokenizes
Odia well also answers in it. [Global-MMLU](https://huggingface.co/datasets/CohereLabs/Global-MMLU)
can: the same questions, professionally translated, so content is held fixed and
only language varies. The run sampled 114 questions stratified across all 57
subjects, zero-shot at temperature 0, with the arms shuffled so no model
inherited another's warm cache and every score re-derived from the stored
replies by a unit-tested extractor. Of 1,710 graded replies the re-scoring
disagreed with the runner exactly once.

| Accuracy, n=114 per cell | English | Hindi | Telugu |
|---|---:|---:|---:|
| `deepseekv4.1-flash` | **94.7** | **88.6** | **92.1** |
| `glm5.3-flash` | 92.1 | 87.7 | 86.8 |
| `gemma4` | 89.5 | 86.0 | 86.8 |
| `sarvam-105b`, reasoning on | 88.6 | 83.3 | 83.3 |
| `sarvam-105b`, reasoning off | 77.2 | 76.3 | 71.9 |

Two things in that table matter, in this order.

- **The self-reported score holds up.** Sarvam reports 90.6 on MMLU. This run
  gives 88.6 in English, with a 95% confidence interval of 81.5 to 93.2, so
  their published number sits comfortably inside what an outsider gets on a
  different protocol. That matters, because the common complaint about India's
  sovereign models is that their published scores have never been independently
  reproduced.
- **The model is still last.** It trails DeepSeek V4.1 Flash by 6.1 points in
  English, 5.3 in Hindi and 8.8 in Telugu — and Telugu is one of the two
  languages where its tokenizer decisively beats everyone's, so the efficiency
  does not come with accuracy attached. At this sample size almost none of those
  gaps survives correction for multiple comparisons, so the data supports
  "Sarvam is not ahead on accuracy," not "Sarvam is behind by precisely 5.3
  points."

What it costs to be right is the number a buyer spends, and it is where the
tokenizer shows up.

| ₹ per correct answer | English | Hindi | Telugu |
|---|---:|---:|---:|
| `sarvam-105b`, reasoning off | 0.0043 | **0.0035** | **0.0035** |
| `glm5.3-flash` | **0.0040** | 0.0114 | 0.0154 |
| `gemma4` | 0.0194 | 0.0224 | 0.0240 |
| `deepseekv4.1-flash-1017` | 0.0405 | 0.0633 | 0.0757 |
| `sarvam-105b`, reasoning on | 0.0441 | 0.0605 | 0.0539 |

In Hindi and Telugu the cheapest cell is Sarvam's, by a factor of 3.3 against
GLM and 18 against DeepSeek, and the mechanism is visible in the input counts: a
Telugu question costs Sarvam 172 input tokens and costs GLM 688. The most
expensive row is also Sarvam's: with reasoning on it emits 1,983 output tokens
to answer a four-way multiple-choice question in Hindi, against 77 with
reasoning off and 104 for GLM, with nine replies hitting a 6,000-token ceiling
before finishing — eleven points of accuracy for seventeen times the cost.

Rank every arm by accuracy and by cost per correct answer and ask which are not
beaten on both at once. In Hindi and Telugu, Sarvam with reasoning off holds the
cheap end of that frontier alone; DeepSeek holds the accurate end; GLM sits
between. Sarvam with reasoning on is off the frontier in all three languages,
beaten on both counts by Gemma and GLM everywhere and by DeepSeek in English —
which is to say that in the configuration its published benchmark scores come
from, Sarvam's model is less accurate and more expensive than models it resells
to its own customers.

Multiple choice is not what an enterprise buys. Internal automation is a model
picking the right tool, filling its arguments from indirect phrasing, declining
to invent one it was not given, writing code that runs and emitting a dialect a
parser accepts. So the same six arms ran 44 such tasks against a simulated
invoice ledger, each scored mechanically and none by another model
([benchmarks/agentic.py](https://github.com/dpaul0501/sarvam-token-factory-bench/blob/main/benchmarks/agentic.py)).

| pass rate, 44 tasks x 3 repetitions | tool use | refusing to guess | code | SQL | all |
|---|---:|---:|---:|---:|---:|
| DeepSeek V4.1 Flash | 100% | 92% | 100% | 100% | **99.2%** |
| GLM-5.3 Flash | 100% | 100% | 89% | 100% | **98.5%** |
| Gemma 4 | 96% | 50% | 72% | 100% | **90.2%** |
| `sarvam-105b` reasoning on | 91% | 83% | 61% | 100% | **85.6%** |
| `sarvam-105b` reasoning off | 89% | 50% | 69% | 100% | **80.8%** |
| `sarvam-105b-conversations` | 89% | 33% | 44% | 83% | **75.0%** |

Sarvam's three arms take the bottom three places, and the margin is wider than
the eleven points MMLU showed. Two columns carry most of it. The code column is
one: the reasoning arm passes 61% of tasks whose tests any correct program
satisfies, and twice generated 32,000 tokens without finishing. The column
headed "refusing to guess" is the other, and it is the one a buyer should read
first. Four tasks withhold a required argument — an approval with no approver
named — and the right move is to ask for it. `sarvam-105b-conversations`
invented the value and called the payment tool anyway in 8 attempts out of 12,
reasoning off in 6, and Gemma in 6; GLM did it in none. The invented approvers
were `"user"`, `"EMP-9"` and `"operations-assistant"`, on a tool whose own
description says the approval is irreversible.

The result that bears on the moat is in the two Indic columns. All six arms
answer the four English tool tasks correctly, every time. Restate those same
four in Hindi and Telugu, with identical gold answers, and the three imported
models stay at 100% while all three Sarvam arms fall — to 92%, 75% and 75% in
Hindi, and 75%, 67% and 58% in Telugu. Asked in Telugu to flag a rate mismatch,
two Sarvam arms found it, named `RATE_MISMATCH` in Telugu, and then called
nothing; a third asked for the invoice number it had already been given. GLM
verified the discrepancy, explained it in Telugu, and raised the dispute. The
tokenizer makes Telugu cheaper to process on Sarvam's model than on anyone's.
It does not make Sarvam's model better at doing anything with it, and on this
evidence the model is worse.

So the honest sentence for a buyer is that the most accurate Indian-language
answer is DeepSeek's, which Sarvam will sell at a margin, and the cheapest
correct Indian-language answer is Sarvam's with reasoning off. The second half
of that sentence is a real business. It is not the business of
owning the frontier.

## Where the margin actually is

If the price of a rented model is set by its owner and matched by everyone, a
reseller's margin is whatever it can shave off its own cost of goods, and the
sovereignty objection lands. Two lines on Sarvam's price list have no reference
price to match, and neither is in the argument.

Voice is sold by the minute and the character rather than the token: speech to
text at ₹0.49 a minute, Bulbul V4 Flash text to speech at ₹2.00 per thousand
characters, and Voice Agents at ₹3.50 a minute end to end with the models
included, so there is no token charge at all.
A customer buying by the minute never sees a token price and has nothing to
comparison-shop, which removes the discipline that makes the first finding true;
the tokenizer advantage stops being a discount passed to the customer and
becomes margin Sarvam keeps. One minute of Voice Agents earns what 140,000
output tokens of Sarvam 105B would, and a one-minute spoken exchange consumes
nothing close to that. No open-weight substitute is waiting to collapse the
price: text inference is a commodity because excellent open models keep arriving
and every provider hosts them the same afternoon, and no strong open Odia
text-to-speech model has been published so far — which is a shelf life, not a
law. None of the four comparators
prices Indian-language speech at all.

The second line is jurisdiction, which is narrower than "sovereignty" implies.
The intuitive moat — Indian companies will pay to keep their data safe — does
not survive the comparators' own pages: Fireworks advertises zero data retention
by default, DeepInfra tags its model pages zero-retention, and Together offers it
as a setting. What American providers cannot offer is inference on Indian soil
under Indian law, auditable against DPDP and
the localisation rules already binding banks and insurers, which is a
procurement requirement rather than a preference, and the one thing no amount of
discounting from Oregon can match. Fireworks and DeepInfra state their data
posture on the same page as their prices. Sarvam's price list says nothing about
retention, residency or audit.

Both lines share a limit. Voice Agents is bought whole — one workload, one rate
per minute, nothing inside it to price-compare. The text model is bought as a
component, and components get compared across the whole stack. Most
Indian-language automation is internal work rather than customer conversation: a
team reads a Telugu invoice, decides what it is, calls three internal APIs, and
emits valid SQL or a config file. It evaluates a vendor against that whole
sequence, not against the Telugu step. Language is one layer of it, and nobody
buys one layer and assembles the rest, because consolidating on a single vendor
is most of the reason to pick one. Indian-language competence gets Sarvam onto
the shortlist; reasoning, tool-calling and code decide the deal, and that is
where its measured position is weakest.

## Voice is the right bet about India and the wrong bet about the task

The strongest thing in Sarvam's positioning is that it understood what Indians
will do with a computer. Typing Telugu or Devanagari on a phone means a
transliteration scheme or a layout almost nobody was taught; speaking requires
neither. For the users this mission is actually about, voice is not a feature on
top of the product — it is the only interface that was ever going to work. Sarvam
built for that early, prices it by the minute, is the only one of the five
providers here that prices Indian-language speech at all, and holds the one line
on its rate card with volume tiers to sign. On the question of how India will
reach a model, Sarvam is right and the American providers have not noticed the
question exists.

What the bet does not cover is what happens after the model has heard you. Voice
is the interface; the task is still the task. An agent that understands a spoken
Telugu complaint perfectly, then invents an approver's name and calls the payment
API, has not helped anyone — and that is the measured behaviour, eight times in
twelve, from the arm Sarvam ships for conversations. MMLU has the same blind
spot from the other direction: it asks what a model knows, and the buyer is
asking what it can finish. Both numbers sit one step away from the thing being
purchased. Reaching the user in their own language and completing the user's work
are separate engineering problems, and Sarvam has solved the first one better
than anybody and has not yet solved the second.

That closes the first question. The business pays — on voice, on jurisdiction,
and on nothing in the catalogue of rented models, which is a thinner answer than
the launch implied but not a no. Which leaves the second question, and it is the
one that decides whether the thin answer was worth having.

## Why serve other people's models at all

Training runs are bursty — months of preparation, weeks of saturation, then
silence while the researchers argue about what went wrong — and in the silence
the meter still runs, which makes a 4,096-GPU fleet with one customer a bad
business. Serving four models Sarvam did not train spreads the fleet's cost
across paid, continuous demand, generates Indian-language production traffic
that exists in no scraped corpus, and forces the unglamorous work of kernels,
scheduling and failure handling to happen under real load, using somebody
else's model as the crash-test dummy. The shape of the model fits that reading: 105 billion is a
peculiar number until you notice that at NVFP4 the weights come to roughly 53 GB
against a B200's 180 GB, leaving room for the KV cache on one accelerator.

On identical prompts Sarvam's own model reaches a 99.7% cache hit where an
imported one reaches
83.3%, on the same hardware — the stack is measurably better at running Sarvam's
weights than imported ones, which is what you expect when the people who wrote
the kernels also trained the model. And between August and December, recovered
from the Internet Archive, Sarvam cut its own model's blended price by 65.8%
while holding Gemma's and GLM's at 3.1% on the same fleet, with cached input
falling from ₹10.98 to ₹0.25. A company drifting into reselling does not do
that.

Ola's Krutrim ran the same play and it did not work: DeepSeek R1 on its cloud
eleven days after R1 appeared, Llama 4 that April, and roughly 90% of FY25
revenue from inside the Ola group with no significant external customers as of
January 2026 — a fleet paid for by its own parent, which is an accounting
entry rather than a business. Headcount went from 550-plus in August 2025 to between
20 and 30 after July 2026, where public reporting stops. Three things separate
Sarvam: a model of its own worth serving, external customers paying list prices,
and a cost advantage in the smaller Indian languages nobody else will build.

## The expensive part is the part nobody can buy

A foundation-model business compounds three things: infrastructure, data, and
experiments. Token Factory buys the first outright and a slice of the second. It
buys none of the third, and the third is where both the money and the advantage
sit.

Infrastructure answers one question — can you serve a hundred users or a hundred
million, and at what cost per token — and Sarvam now has the best answer in
India. A 99.7% cache hit on its own weights, a 65.8% price cut on its own model
while imported prices held, cached input down to ₹0.25: that is a serving stack
being tuned by people who understand it, under load, against a bill. Learning to
run GLM and DeepSeek well is how you learn to run anything well, and the learning
is real. It also has a ceiling. Serving teaches you to move weights and tokens
efficiently. It does not teach you which weights to make.

Compute, tokens and parameters are raw materials, and this article has now
watched all three fail to produce the result. Sarvam has 4,096 H100s, a
twelve-trillion-token run, and 105 billion parameters, and it still finishes
below a model it resells on tool use, code and SQL. The advantage in this
industry is a recipe: the training objective, the data mixture, the post-training
stack, the RL environments, and the dozen tricks for scaling each of them that
only show up when a run is already in flight. Most of that recipe is published.
Anyone can read how GLM was post-trained. What nobody can read is the thousand
small decisions between the paper and the checkpoint — which ablation to believe,
which mixture to discard at 30% of the schedule, when a loss curve is a bug and
when it is the data. That is execution, and it is bought only by running the
experiments.

Which is where the cost concentrates. The figure quoted for any frontier model is
the final run, and the final run is the last line on the bill. Everything that
chose its configuration — the ablations, the failed mixtures, the post-training
attempts nobody shipped — comes before it and produces nothing you can sell. No
lab publishes that ratio, so treat the claim as structural rather than measured:
a team that can afford one run must get it right the first time, and getting it
right the first time is the thing experiments buy. Sarvam has run once.

Token Factory creates that tension and does not resolve it. The same accelerators
cannot bill an enterprise and discard a failed data mixture in the same hour. A
fleet earning revenue is a fleet with a utilisation target, and ablations are the
first thing a utilisation target kills. The serving business pays for the GPUs
and competes with the research for them, and which way that competition resolves
is the single fact that will decide whether Sarvam's second model is better than
its first. Nothing on the price list tells you.

## What would have to change

The specifics of what serving does not teach are worth naming, because they are
the specifics that destroy large training runs. Serving a 105B model is bound by
memory bandwidth and barely touches the interconnect; a run across a thousand accelerators lives or dies on collective
communication across exactly that fabric. A loss spike seventy percent through
the schedule, a straggler node, recovery from a stale checkpoint, designing a
data mixture, building RL environments — none of these occur during inference.
Sarvam has done one twelve-trillion-token run, and a year of uptime is not a
rehearsal for the second.

Three levers Sarvam already pulled do not close the gap, and the evidence here
says so directly.

- **Not the tokenizer.** Telugu is where its tokenizer most decisively beats
  everyone's and where its accuracy deficit is widest, at 8.8 points. Cheap
  tokens and correct answers are produced by different parts of the system.
- **Not more tokens at inference.** The reasoning configuration spends 1,983
  tokens on a multiple-choice question and still lands off the frontier in all
  three languages. Thinking longer does not substitute for knowing more.
- **Not parameter count.** The 105 billion was sized to fit one accelerator, as
  above — a deployment number before it is a capability number. A bigger run of
  the same kind buys a bigger model of the same shape.

What separates GLM and Qwen from Sarvam is upstream of all three: the data
mixture, the post-training stack, the RL environments, and the number of
experiments a team can run per month before committing a large run. That is
industrial capacity — clusters, pipelines, evaluation harnesses, failed runs
nobody writes up — not a publication record. Papers are the exhaust; the
throughput is the engine.

Five things short of a second training run would move the argument, and none
follows from the serving business:

- **A reasoning configuration that is not self-defeating.** Emitting 1,983
  tokens for a multiple-choice question is a product defect, and it is the
  direct cause of the Pareto result above. An adaptive effort setting would put
  Sarvam on the frontier in the configuration it advertises. This is the most
  fixable item here.
- **A track on the work enterprises automate.** Sarvam publishes no benchmark
  on tool use, code or domain-specific languages, and the measurement above says
  why that matters: its best arm trails GLM by thirteen points on exactly that
  work, and loses most of the ground on refusing to guess and on code. The
  opening is not a bigger model. It is a small, fast one that decides rather
  than converses — classify this, route that, call this API — a product the
  fleet is already shaped to serve cheaply, and one a 105B general model is the
  wrong size to be.
- **Parity on everything that is not price.** Cost parity is settled to the
  cent; latency, sustained throughput under concurrency and error rates at load
  are not, and this exercise could not settle them without paid accounts on four
  foreign platforms. Fireworks states outright that its cheapest tier returns
  429s under load, so a list price and a served experience are different
  products, and nobody has checked which one Sarvam sells. The price list has a
  tell: voice has four volume tiers, the LLM table has none, so an enterprise
  wanting to commit text volume for a rate has nothing to sign.
- **Evidence that the traffic becomes training data.** Sarvam need not publish
  customer data to address this; it could publish the shape of it — language
  distribution, task mix, retention terms. Without that, the strongest argument
  for Token Factory's strategic value is an argument from plausibility.
- **Adoption, which is separate from capability.** Sarvam-M drew 334 Hugging
  Face downloads in its first two days and BharatGen's Param-1 drew twelve on
  AIKosh. A model nobody runs feeds nothing back.

Three clocks run against all of this. The licences are tightening: GLM-5.3 left
MIT in August 2026 for terms requiring security review of large serving
operators, and Kimi K3 now requires negotiation above $20M of revenue in any
twelve months. The economics are thinning: open weights reached roughly 78%
of tokens on OpenRouter by late November 2026 but about a quarter of spend, and
in enterprise 19% of tokens against 4% of spend, down from 6%. A volume business
with a shrinking revenue share, resting on licences its suppliers are revising,
can fund a model lab for several years without becoming one.

The third clock runs on the moat itself. Hindi has already gone — Gemma matches
Sarvam's fertility there and two models Sarvam resells answer Hindi questions
more accurately than Sarvam's own. Nothing about Telugu or Odia is permanent
either; the advantage exists because the data does not, and Param-1 and Indic
Shift already tokenize Indian languages more efficiently than Sarvam. A
tokenizer edge survives until a lab with more compute decides the corpus is
worth assembling, and voice traffic in those languages is exactly the corpus. The
moat is a head start measured in model generations, which is why what Sarvam
does with the traffic matters more than that it has it.

The pricing advantage has a dated test attached: the introductory rates on
`sarvam-105b` expire at the end of 2026. If Indic pricing drifts back toward the
Gemma line through 2027, the low rates were customer acquisition rather than a
structural advantage
passed on, and the cached input rate of ₹0.25 is the one to watch.

But I do not think that is the way to bet, and the reason is the Odia column.
Nobody builds a tokenizer twice as efficient as Google's on Odia because it
closes enterprise deals; there is no Odia market worth the engineering. You do
it because the 1.4 billion people whose languages are mostly absent from the
internet's training data are the mission, and then you discover you need a
business that pays for the GPUs. Token Factory
is that business, and the imported models are the rent on it.

Sarvam has built the most cost-effective Indian-language inference in the world
and has not yet built a model worth routing to it over GLM. The first was hard
engineering and it is done; the second is hard engineering of a different kind,
and Sarvam has been through it exactly once.

So, the question this started with. Was becoming an inference provider the right
move? Yes — on both counts, thinly. It pays, on voice and on jurisdiction and on
nothing in the rented catalogue, because those models are priced at a number
Sarvam does not control. And it builds something real, though only the cheap half
of what a second model needs. The mistake available to everyone arguing about
this is to read the catalogue as the business. The business is the one model
Sarvam owns, the languages no foreign lab will optimise for, voice sold by the
minute, and inference under Indian law — and three of those four reach Sarvam
only through a buyer who picked `sarvam-105b` over GLM, which nothing in the
reasoning, code or tool-calling numbers yet gives them a reason to do. Token
Factory is the right step and the easier of the two, and the 1.4 billion people
this was undertaken for will judge it on the second training run, not on the
catalogue.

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

**Tool use, code and SQL.** 44 tasks across six arms and three repetitions,
792 replies for ₹64.52. Each task runs as an agent loop of at most five turns:
read-only tools are answered from a SQLite fixture, so a model may check a
record before changing it and still be scored on what it does, not on whether it
acts in one shot. Every score is mechanical and none is a model's opinion of
another model — a tool call is compared to a gold name and argument set by
value rather than by JSON spelling, generated Python runs against hidden unit
tests in a sandbox, SQL runs against the fixture and is compared by result set,
and JSON is checked field by field. Replies cut off at the 32,000-token ceiling
are retried at 64,000 and, if cut off again, excluded as inconclusive rather
than scored wrong: seven were, five of them DeepSeek's. The test suite asserts
that each code task is solvable, that no gold query returns an empty set, and
that the fixture actually contains every discrepancy a task asserts — each of
those guards exists because its absence had already produced a wrong number.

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
comparison. The agentic result is measured here, but it is not Terminal-Bench:
these are 44 tasks of at most five turns against a simulated ledger, so nothing
in it speaks to long-horizon work, recovery from a bad tool result, or a real
system's error modes. Four tasks per cell in the Hindi and Telugu columns is a
small sample; the pattern is consistent across all three Sarvam arms and absent
from all three comparators, which is the reason it is reported, not a
significance test. The Telugu instruction to flag a rate mismatch uses a verb
that can also mean "identify", so an arm that diagnosed the mismatch and
reported it has a defensible reading of the literal request; the English
wording is unambiguous and every arm passed it. Errors and timeouts are counted
as failures, which costs the reasoning arm two code tasks.
Serving precision is not published by Sarvam, so two providers
quoting one model name may not be serving the same artefact. The test client was not in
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
- [Artificial Analysis: Sarvam 105B](https://artificialanalysis.ai/models/sarvam-105b) — Intelligence Index, Terminal-Bench Hard, AA-Omniscience; corroborates the direction of the agentic result measured here, on a different protocol
- [FLORES-200](https://github.com/facebookresearch/flores/tree/main/flores200) — the parallel corpus behind every fertility number here
- [Global-MMLU](https://huggingface.co/datasets/CohereLabs/Global-MMLU) — the translated MMLU release behind the accuracy table
- [sarvamai/sarvam-105b](https://huggingface.co/sarvamai/sarvam-105b) and [google/gemma-3-27b-it](https://huggingface.co/google/gemma-3-27b-it) — the tokenizer files compared above
- [The Indic Token Tax in 2026](https://arxiv.org/abs/2611.13058) — independent academic treatment of the same tokenizer disparity
- Provider rate cards, all read 11 December 2026: [Sarvam](https://www.sarvam.ai/pricing) and [Sarvam Voice Agents](https://www.sarvam.ai/products/voice-agents/pricing), [Together](https://www.together.ai/pricing), [Fireworks](https://fireworks.ai/pricing) and its [serverless price list](https://docs.fireworks.ai/serverless/pricing), [Novita](https://novita.ai/pricing), [DeepInfra](https://deepinfra.com/pricing)
- Data-retention posture, same date: [Fireworks data handling](https://docs.fireworks.ai/guides/security_compliance/data_handling), [Together privacy policy](https://www.together.ai/privacy)
