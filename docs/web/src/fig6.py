# -*- coding: utf-8 -*-
"""Figure 6: the same model, five price lists. Three series, palette not cycled."""
import io, json
from figs import fig, legend, grouped

SER = [("Sarvam", "s1"),
       ("Together / Fireworks / Novita", "s2"),
       ("DeepInfra (promotional)", "s3")]

# USD per 1M input tokens. Sarvam converted at the rate its own list implies.
F6 = fig(
 "What the same model costs on five platforms",
 "Input, US dollars per million tokens, list prices from each provider&rsquo;s own "
 "pricing page on 11 December 2026. Shorter is cheaper.",
 legend(SER) + grouped([
   ("GLM 5.3",                  [1.400, 1.40,  0.563]),
   ("GLM 5.3 Flash",            [0.150, 0.15,  0.150]),
   ("DeepSeek V4.1 Flash 1017", [0.278, 0.30,  0.098]),
 ], SER, vmax=1.5, fmt="${:.3f}", ticks=[0, 0.5, 1.0, 1.5]),
 "Together quotes 1.26 on GLM 5.3, 10% under Fireworks and Novita, which agree "
 "at 1.40; the middle series shows that shared figure. DeepInfra&rsquo;s page flags "
 "both discounted rows as promotional, 38% and 51% off. Fireworks also sells all "
 "three at half these rates on a spot tier that its own documentation says can "
 "return 429s under load.",
 "Sarvam publishes in rupees; the bars convert at &#8377;90 to the dollar, which is "
 "the rate Sarvam&rsquo;s own list implies rather than a market rate &mdash; no dated "
 "December 2026 rate was available. On GLM 5.3 Flash that conversion is exact in "
 "all eight price cells. Source: SarvamBench, from the five pricing pages.")

d = json.load(io.open("figs.json", encoding="utf-8"))
d["F6"] = F6
io.open("figs.json", "w", encoding="utf-8").write(json.dumps(d))
print("F6 built:", len(F6))
