# Cross-provider pricing and corrected cost figures

Captured 2026-12-11. Sarvam prices verified against https://www.sarvam.ai/pricing;
comparators against each provider's own pricing page. Source URLs are in
`data/pricing-2026-12-11.json`. No aggregator figures are used.

## Does the market quote one price per model?

model                       field    reference $                      quotes
----------------------------------------------------------------------------
GLM 5.3                     input   no agreement            0.563, 1.26, 1.4
GLM 5.3                     output  no agreement              2.5, 3.96, 4.4
GLM 5.3 Flash               input           0.15                        0.15
GLM 5.3 Flash               output           0.5                         0.5
DeepSeek V4.1 Flash 1017    input            0.3                  0.098, 0.3
DeepSeek V4.1 Flash 1017    output           1.2                  0.294, 1.2


## Implied INR/USD rate at which Sarvam equals each provider

model                       field       together   fireworks      novita   deepinfra
------------------------------------------------------------------------------------
GLM 5.3                     input          100.0        90.0        90.0       223.8
GLM 5.3                     output          98.5        88.6        88.6       156.0
GLM 5.3 Flash               input           90.0        90.0        90.0        90.0
GLM 5.3 Flash               output          90.0        90.0        90.0        90.0
DeepSeek V4.1 Flash 1017    input           83.3        83.3        83.3       255.1
DeepSeek V4.1 Flash 1017    output          87.5        87.5        87.5       357.1

Against the reference price only, the implied rates are 83.3, 87.5, 90.0, 90.0.
Median 88.8 INR/USD; spread (max/min) 1.080.
No dated December 2026 spot rate was available, so this median is
used below as Sarvam's own implied rate rather than a market rate.


## Sarvam's price as a multiple of each provider's

(at 88.8 INR/USD. 1.00 = parity. Above 1 = Sarvam dearer.)

Read this table with care. The rate used is itself the median rate
implied by Sarvam's own price sheet, so Sarvam landing near 1.00 is
partly an artefact of that choice. The findings that do not depend
on any rate are the ones above: the implied rates cluster in a 1.08
band and are exactly 90.0 in all eight GLM 5.3 Flash cells. What this
table adds is the gap between providers, which no rate affects:
DeepInfra and Fireworks spot sit a factor of 1.9 to 4.0 below the
list price that Sarvam, Together, Fireworks and Novita share.

model                       field          together      fireworks         novita      deepinfra fireworks spot
--------------------------------------------------------------------------------------------------------
GLM 5.3                     input              1.13           1.01           1.01           2.52           2.03
GLM 5.3                     output             1.11           1.00           1.00           1.76           2.00
GLM 5.3 Flash               input              1.01           1.01           1.01           1.01           2.03
GLM 5.3 Flash               output             1.01           1.01           1.01           1.01           2.03
DeepSeek V4.1 Flash 1017    input              0.94           0.94           0.94           2.87           1.88
DeepSeek V4.1 Flash 1017    output             0.99           0.99           0.99           4.02           1.97


## Sarvam's own model vs the cheapest undiscounted rented model

field              Sarvam 105B   GLM 5.3 Flash    ratio
-------------------------------------------------------
input                   10.00          13.50     0.74
cached_input             0.25           2.50     0.10
output                  25.00          45.00     0.56

INR per 1M tokens, both on Token Factory. The rented model is the
cheapest third-party option Sarvam sells; its price is the global
reference price, so this ratio is also Sarvam's own model against
the world's cheapest price for a comparable rented model.


## Voice: priced per minute and per character, not per token

Voice Agents, pay as you go: INR 3.50 per minute, end to end,
models included, GST excluded.
Bulbul V4 Flash text to speech: INR 2.00 per 1,000 characters.
Speech to text, real time: INR 0.49 per minute.

One minute of Voice Agents earns the same revenue as 140,000 output
tokens of Sarvam 105B (INR 25 per 1M). A one-minute spoken exchange does not
consume anything close to that many tokens, so a voice minute is
priced orders of magnitude above the token cost underneath it.

No provider in the comparator set publishes a price for Indian-language
text to speech or speech to text, so there is no reference price to match.


# Cost per correct answer (corrected)

The DeepSeek V4.1 Flash 1017 price used in earlier runs was wrong
(INR 14 / 0.25 / 55). The published price is INR 25 / 0.50 / 105.
Pareto membership is unchanged; the DeepSeek rupee figures are not.

arm             lang        acc%  in_tok out_tok  Rs/question  Rs/correct
--------------------------------------------------------------------------
s105b-reason    English     88.6     141    1539      0.03906     0.04409
s105b-reason    Hindi       83.3     164    1983      0.05041     0.06050
s105b-reason    Telugu      83.3     172    1767      0.04492     0.05390
s105b-noreason  English     78.1     145     103      0.00335     0.00429
s105b-noreason  Hindi       76.3     168      77      0.00267     0.00350
s105b-noreason  Telugu      71.9     176      61      0.00248     0.00345
gemma4          English     89.5     141     138      0.01738     0.01943
gemma4          Hindi       86.0     165     150      0.01925     0.02239
gemma4          Telugu      86.8     198     155      0.02085     0.02401
glm53-flash     English     92.1     137      40      0.00364     0.00395
glm53-flash     Hindi       87.7     396     104      0.01003     0.01143
glm53-flash     Telugu      86.8     688      91      0.01340     0.01543
dsv41-flash     English     94.7     154     329      0.03837     0.04050
dsv41-flash     Hindi       88.6     288     466      0.05611     0.06333
dsv41-flash     Telugu      92.1     359     580      0.06969     0.07566

Rs per CORRECT answer, ratio vs the cheapest arm in that language

arm                  English       Hindi      Telugu
s105b-reason            11.2x        17.3x        15.6x
s105b-noreason           1.1x         1.0x         1.0x
gemma4                   4.9x         6.4x         7.0x
glm53-flash              1.0x         3.3x         4.5x
dsv41-flash             10.3x        18.1x        22.0x


English
  glm53-flash       92.1%  Rs0.00395/correct   FRONTIER
  s105b-noreason    78.1%  Rs0.00429/correct   dominated by glm53-flash
  gemma4            89.5%  Rs0.01943/correct   dominated by glm53-flash
  dsv41-flash       94.7%  Rs0.04050/correct   FRONTIER
  s105b-reason      88.6%  Rs0.04409/correct   dominated by gemma4, glm53-flash, dsv41-flash

Hindi
  s105b-noreason    76.3%  Rs0.00350/correct   FRONTIER
  glm53-flash       87.7%  Rs0.01143/correct   FRONTIER
  gemma4            86.0%  Rs0.02239/correct   dominated by glm53-flash
  s105b-reason      83.3%  Rs0.06050/correct   dominated by gemma4, glm53-flash
  dsv41-flash       88.6%  Rs0.06333/correct   FRONTIER

Telugu
  s105b-noreason    71.9%  Rs0.00345/correct   FRONTIER
  glm53-flash       86.8%  Rs0.01543/correct   FRONTIER
  gemma4            86.8%  Rs0.02401/correct   dominated by glm53-flash
  s105b-reason      83.3%  Rs0.05390/correct   dominated by gemma4, glm53-flash
  dsv41-flash       92.1%  Rs0.07566/correct   FRONTIER
