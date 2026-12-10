# -*- coding: utf-8 -*-
"""Figure blocks. Three series max, so the validated palette is never cycled."""

def legend(items):
    sp = "".join(f'<span><i class="key" style="background:var(--{c})"></i>{n}</span>'
                 for n, c in items)
    return f'<div class="legend">{sp}</div>'

def grouped(groups, series, vmax, fmt="{:.2f}x", ticks=None):
    """groups: [(label, [v1,v2,v3])]; series: [(name,colorvar)]"""
    out = []
    gridlines = ticks or []
    for lab, vals in groups:
        rows = []
        for (name, col), v in zip(series, vals):
            w = max(1.2, 100 * v / vmax)
            rows.append(
                f'<div class="row"><div class="bar" style="width:{w:.2f}%;'
                f'background:var(--{col})"></div><div class="v">{fmt.format(v)}</div></div>')
        g = "".join(f'<i style="left:{100*t/vmax:.2f}%"></i>' for t in gridlines)
        out.append(
            f'<div class="grp"><div class="grplab">{lab}</div>'
            f'<div class="plot"><div class="grid">{g}</div>'
            f'<div class="rows">{"".join(rows)}</div></div></div>')
    ax = ""
    if gridlines:
        ax = ('<div class="axis">'
              + "".join(f"<span>{t:g}</span>" for t in gridlines) + "</div>")
    return "".join(out) + ax

def fig(title, sub, inner, note, caption, wide=True):
    w = ' class="wide"' if wide else ""
    return (f"<figure{w}><div class=\"card\">"
            f'<p class="ftitle">{title}</p><p class="fsub">{sub}</p>'
            f'{inner}<p class="fnote">{note}</p></div>'
            f"<figcaption>{caption}</figcaption></figure>")

SER3 = [("Gemma 3 27B", "s1"), ("DeepSeek V3.1", "s2"), ("GLM-4.5-Air", "s3")]

# ---- Figure 1: fertility ratio vs Sarvam (offline tokenizer files)
F1 = fig(
 "How many more tokens the same sentence costs",
 "Relative to Sarvam 105B = 1.00. Lower is cheaper. Measured on 1,012 "
 "translated sentences per language.",
 legend(SER3) + grouped([
   ("English", [1.00, 1.00, 1.00]),
   ("Hindi",   [1.00, 2.13, 3.64]),
   ("Tamil",   [1.00, 2.08, 5.22]),
   ("Telugu",  [1.22, 2.57, 5.72]),
   ("Punjabi", [1.73, 2.86, 5.05]),
   ("Odia",    [2.45, 3.86, 8.69]),
 ], SER3, vmax=9.0, ticks=[0, 2, 4, 6, 8]),
 "tokenizers 0.22.2 &middot; published tokenizer.json &middot; FLORES-200 devtest "
 "&middot; no special tokens &middot; Qwen3 omitted: its public tokenizer is not "
 "the revision Token Factory serves",
 "English is the control and lands within 2% across all five families. Sarvam "
 "ties Gemma on Hindi and Tamil and separates on the lower-resource scripts. "
 "Source: SarvamBench.")

# ---- Figure 2: cost per million characters (served, paired)
SER2 = [("sarvam-105b", "s1"), ("glm5.3-flash", "s2"), ("gemma4", "s3")]
F2 = fig(
 "What a million characters of input costs",
 "List prices, GST excluded, on the tokens each model actually billed for the "
 "same sentences.",
 legend(SER2) + grouped([
   ("English", [2.07, 2.78, 7.26]),
   ("Hindi",   [2.65, 12.07, 9.29]),
   ("Tamil",   [2.62, 18.08, 9.17]),
   ("Telugu",  [2.87, 22.56, 12.49]),
   ("Odia",    [2.96, 33.40, 24.68]),
 ], SER2, vmax=34.0, fmt="&#8377;{:.2f}", ticks=[0, 10, 20, 30]),
 "api.sarvam.ai/v2 &middot; 50 FLORES sentences per language &middot; paired on "
 "sentences every model returned &middot; prices read 2026-12-09 &middot; GST excluded",
 "The published rates differ by 35%. On English that is what you pay; on Odia "
 "the gap is eleven to one. Source: SarvamBench.")

# ---- Figure 3: accuracy vs cost per correct answer, Hindi (frontier)
PTS = [  # (label, Rs per correct, accuracy %, on_frontier)
 ("sarvam-105b, reasoning off", 0.00350, 76.3, True),
 ("glm5.3-flash",               0.01143, 87.7, True),
 ("gemma4",                     0.02239, 86.0, False),
 ("deepseekv4.1-flash",         0.03347, 88.6, True),
 ("sarvam-105b, reasoning on",  0.06050, 83.3, False),
]
import math
W, H, PADL, PADR, PADT, PADB = 700, 330, 54, 16, 14, 46
x0, x1 = math.log10(0.0028), math.log10(0.075)
def sx(v): return PADL + (math.log10(v) - x0) / (x1 - x0) * (W - PADL - PADR)
def sy(a): return PADT + (92 - a) / (92 - 70) * (H - PADT - PADB)
parts = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Accuracy against cost '
         'per correct answer in Hindi. Sarvam with reasoning off is cheapest at 76.3 '
         'percent. DeepSeek is most accurate at 88.6 percent. Sarvam with reasoning on '
         'is both less accurate and more expensive than three other models.">',
         f'<g font-family="Archivo, sans-serif" font-size="12">']
for a in (75, 80, 85, 90):
    parts.append(f'<line x1="{PADL}" y1="{sy(a):.1f}" x2="{W-PADR}" y2="{sy(a):.1f}" '
                 'stroke="var(--line)" stroke-width="1"/>')
    parts.append(f'<text x="{PADL-9}" y="{sy(a)+4:.1f}" fill="var(--text-3)" '
                 f'text-anchor="end">{a}%</text>')
for t in (0.003, 0.01, 0.03, 0.06):
    parts.append(f'<text x="{sx(t):.1f}" y="{H-PADB+26}" fill="var(--text-3)" '
                 f'text-anchor="middle">&#8377;{t:g}</text>')
front = [(c, a) for (_, c, a, f) in PTS if f]
front.sort()
parts.append('<polyline points="' + " ".join(f"{sx(c):.1f},{sy(a):.1f}" for c, a in front)
             + '" fill="none" stroke="var(--s3)" stroke-width="2" '
               'stroke-dasharray="5 4" opacity=".75"/>')
for lab, c, a, f in PTS:
    col = "s1" if f else "text-3"
    parts.append(f'<circle cx="{sx(c):.1f}" cy="{sy(a):.1f}" r="7" '
                 f'fill="var(--{col})" stroke="var(--surface)" stroke-width="2"/>')
    anchor = "end" if c > 0.02 else "start"
    dx = -13 if anchor == "end" else 13
    parts.append(f'<text x="{sx(c)+dx:.1f}" y="{sy(a)+4:.1f}" fill="var(--text)" '
                 f'text-anchor="{anchor}" font-weight="600">{lab}</text>')
parts.append(f'<text x="{PADL}" y="{H-6}" fill="var(--text-2)" font-weight="600">'
             '&#8377; per correct answer (log scale) &rarr;</text>')
parts.append("</g></svg>")
F3 = fig(
 "Accuracy against what it costs to be right, in Hindi",
 "Green dashes join the models that are not beaten on both price and accuracy "
 "at once. Grey points are beaten on both.",
 "".join(parts),
 "Global-MMLU Hindi &middot; 114 items &times; 57 subjects &middot; zero-shot &middot; "
 "temperature 0 &middot; measured tokens at list prices &middot; cached input credited "
 "at its own rate",
 "Sarvam holds the cheap end of the frontier with reasoning off. With reasoning "
 "on it falls off the frontier entirely, beaten on both counts by Gemma, GLM and "
 "DeepSeek. Source: SarvamBench.")

# ---- Figure 4: the price-history control experiment
F4 = fig(
 "Only one row moved",
 "Blended price change, 15 August to 9 December 2026. All three models are "
 "served from the same GPUs, cache and control plane.",
 grouped([
   ("sarvam-105b", [65.8]), ("gemma4", [3.1]), ("glm5.2 &rarr; glm5.3", [3.1]),
 ], [("price cut", "s1")], vmax=70.0, fmt="&minus;{:.1f}%", ticks=[0, 20, 40, 60]),
 "blended 3:1 input:output &middot; GST excluded &middot; August from the Internet "
 "Archive capture of 2026-08-15 &middot; December read direct 2026-12-09",
 "A fleet-wide efficiency gain would have moved all three. Cached input on "
 "sarvam-105b fell from &#8377;10.98 to &#8377;0.25. Source: Sarvam pricing page.")

io_out = {"F1": F1, "F2": F2, "F3": F3, "F4": F4}
import io as _io, json
_io.open("figs.json", "w", encoding="utf-8").write(json.dumps(io_out))
print("figures built:", {k: len(v) for k, v in io_out.items()})
