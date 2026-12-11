import io, json, re
body = io.open("body.html", encoding="utf-8").read()
css  = io.open("base.css.html", encoding="utf-8").read().replace("<style>","").replace("</style>","")
F    = json.load(io.open("figs.json", encoding="utf-8"))

tables = re.findall(r'<div class="tw">.*?</table></div>', body, re.S)
print("tables found:", len(tables))

# 1. the fertility-ratio table becomes the chart: its shape is the finding
t_fert = next(t for t in tables if "relative to Sarvam" in t)
body = body.replace(t_fert, F["F1"], 1)

# 1b. the cross-provider price table becomes the chart
t_xp = next(t for t in tables if "Together" in t and "DeepInfra" in t)
body = body.replace(t_xp, t_xp + "\n" + F["F6"], 1)

# 2. the frontier chart goes after the cost-per-correct table
t_cpc = next(t for t in tables if "per correct answer" in t)
body = body.replace(t_cpc, t_cpc + "\n" + F["F3"], 1)

# 3. the flywheel diagram leads its section
anchor = "<h2>So which parts of the wheel are turning</h2>"
assert body.count(anchor) == 1, "flywheel heading not found"
intro_end = body.find("</p>", body.find(anchor)) + 4
body = body[:intro_end] + "\n" + F["F5"] + body[intro_end:]

# fold the trailing method note into its own panel
i = body.find("<h2>How this was measured</h2>")
if i > 0:
    body = body[:i] + '<div class="method">' + body[i:] + "</div>"

html = f"""<!DOCTYPE html>
<html lang="en"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Sarvam&rsquo;s Token Factory: Distraction or the Right Step?</title>
<meta name="description" content="An independent measurement of Sarvam's Token Factory: tokenizer fertility over 13,156 sentences, Global-MMLU accuracy, and cost per correct answer in Hindi and Telugu.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,600;1,6..72,400&family=Source+Serif+4:ital,opsz,wght@0,8..60,400;0,8..60,600;1,8..60,400&family=Archivo:wght@400;500;600&display=swap" rel="stylesheet">
<style>{css}
.tw{{overflow-x:auto}}
.method p{{margin-bottom:1.1rem}}
.method strong{{color:var(--text)}}
.srcs{{font-family:var(--ui);font-size:.8125rem;line-height:1.7;color:var(--text-2)}}
.srcs li{{margin-bottom:.4rem}}
</style>
</head>
<body>
<main class="wrap">
{body}
</main>
</body></html>"""
io.open("index.html", "w", encoding="utf-8").write(html)
print("index.html bytes:", len(html))
