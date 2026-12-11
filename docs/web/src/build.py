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

def is_item(s):
    return s.strip().startswith("- ")

def grab_list(lines, i):
    """Consume one list. An item may wrap over several source lines; a blank
    line only ends the list if the next non-blank line is not another item."""
    items, cur = [], []
    while i < len(lines):
        s = lines[i]
        if is_item(s):
            if cur: items.append(" ".join(cur))
            cur = [s.strip()[2:].strip()]; i += 1
        elif not s.strip():
            j = i
            while j < len(lines) and not lines[j].strip():
                j += 1
            if j < len(lines) and is_item(lines[j]):
                i = j; continue
            break
        elif cur and not s.startswith(("#", "|", "---")):
            cur.append(s.strip()); i += 1          # continuation of this item
        else:
            break
    if cur: items.append(" ".join(cur))
    return items, i

lines = md.split("\n")
blocks, i = [], 0
while i < len(lines):
    line = lines[i]
    if line.startswith("|"):
        buf = []
        while i < len(lines) and lines[i].startswith("|"):
            buf.append(lines[i]); i += 1
        blocks.append(("table", "\n".join(buf))); continue
    if is_item(line):
        items, i = grab_list(lines, i)
        blocks.append(("list", items)); continue
    blocks.append(("line", line)); i += 1

body, para = [], []
def flush():
    global para
    if para:
        txt = " ".join(para).strip()
        if txt:
            cls = ' class="lede"' if not body else ""
            body.append(f"<p{cls}>{inline(txt)}</p>")
        para = []

in_sources = False
for kind, line in blocks:
    if kind == "table":
        flush(); body.append(table(line)); continue
    if kind == "list":
        flush()
        cls = "srcs" if in_sources else "bul"
        lis = "".join(f"<li>{inline(x)}</li>" for x in line)
        body.append(f'<ul class="{cls}">{lis}</ul>'); continue
    if line.startswith("## "):
        in_sources = line[3:].strip().lower().startswith("sources")
    if line.startswith("### "):
        flush(); body.append(f'<p class="deck">{inline(line[4:])}</p>')
    elif line.startswith("## "):
        flush(); body.append(f"<h2>{inline(line[3:])}</h2>")
    elif line.startswith("# "):
        flush(); body.append(f"<h1>{inline(line[2:])}</h1>")
    elif line.strip() == "---":
        flush(); body.append("<hr>")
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
