import io, re, json, html, sys

md = io.open("article.md", encoding="utf-8").read()

# ---------------------------------------------------------------- markdown
def inline(t):
    t = html.escape(t, quote=False)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    t = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)",
               r'<a href="\2" rel="noopener">\1</a>', t)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"(?<!\*)\*([^*\n]+)\*(?!\*)", r"<em>\1</em>", t)
    t = t.replace("--", "&mdash;").replace("&mdash;&mdash;", "--")
    # html.escape above turned authored entities into literal text; restore them
    for e in ("mdash", "ndash", "rsquo", "lsquo", "ldquo", "rdquo", "hellip",
              "nbsp", "times", "middot", "rarr", "#8377"):
        t = t.replace("&amp;" + e + ";", "&" + e + ";")
    return t

def table(block):
    rows = [r.strip() for r in block.strip().split("\n")]
    cells = [[c.strip() for c in r.strip("|").split("|")] for r in rows]
    head, align, body = cells[0], cells[1], cells[2:]
    al = ["right" if a.endswith(":") else "left" for a in align]
    out = ['<div class="tw"><table>', "<thead><tr>"]
    for h, a in zip(head, al):
        out.append(f'<th style="text-align:{a}">{inline(h)}</th>')
    out.append("</tr></thead><tbody>")
    for r in body:
        out.append("<tr>")
        for c, a in zip(r, al):
            out.append(f'<td style="text-align:{a}">{inline(c)}</td>')
        out.append("</tr>")
    out.append("</tbody></table></div>")
    return "".join(out)

blocks, buf = [], []
for line in md.split("\n"):
    if line.startswith("|"):
        buf.append(line); continue
    if buf:
        blocks.append(("table", "\n".join(buf))); buf = []
    blocks.append(("line", line))
if buf: blocks.append(("table", "\n".join(buf)))

body, para = [], []
def flush():
    global para
    if para:
        txt = " ".join(para).strip()
        if txt:
            cls = ' class="lede"' if not body else ""
            body.append(f"<p{cls}>{inline(txt)}</p>")
        para = []

for kind, line in blocks:
    if kind == "table":
        flush(); body.append(table(line)); continue
    if line.startswith("### "):
        flush(); body.append(f'<p class="deck">{inline(line[4:])}</p>')
    elif line.startswith("## "):
        flush(); body.append(f"<h2>{inline(line[3:])}</h2>")
    elif line.startswith("# "):
        flush(); body.append(f"<h1>{inline(line[2:])}</h1>")
    elif line.strip() == "---":
        flush(); body.append("<hr>")
    elif line.strip().startswith("- "):
        flush()
        if not body or not body[-1].endswith("</ul>"):
            body.append(f'<ul class="srcs"><li>{inline(line.strip()[2:])}</li></ul>')
        else:
            body[-1] = body[-1][:-5] + f"<li>{inline(line.strip()[2:])}</li></ul>"
    elif line.strip().startswith("<!--"):
        flush()
    elif not line.strip():
        flush()
    else:
        para.append(line.strip())
flush()
doc = "\n".join(body)
io.open("body.html", "w", encoding="utf-8").write(doc)
print("blocks:", len(body), "| chars:", len(doc))
