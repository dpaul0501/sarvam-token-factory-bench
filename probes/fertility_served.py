"""Served-model fertility over a FLORES-200 sample, via prompt_tokens."""
import io, json, os, sys, time, urllib.request, random
from concurrent.futures import ThreadPoolExecutor

ENV, CORP, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
BASE = "https://api.sarvam.ai/v2/chat/completions"
MODELS = ["sarvam-105b", "gemma4", "qwen38-27b", "deepseekv4.1-flash-1017", "glm5.3-flash"]
LANGS = {"English":"eng_Latn","Hindi":"hin_Deva","Marathi":"mar_Deva",
         "Tamil":"tam_Taml","Telugu":"tel_Telu","Odia":"ory_Orya"}
N = 50

def key():
    for line in io.open(ENV, encoding="utf-8"):
        if line.strip().startswith("SARVAM_API_KEY="):
            return line.strip().split("=",1)[1].strip().strip('"').strip("'")
    sys.exit("no SARVAM_API_KEY")

K = key()

def ptok(model, text, tries=4):
    body = json.dumps({"model": model, "messages":[{"role":"user","content":text}],
                       "temperature":0, "max_tokens":1}).encode()
    for a in range(tries):
        try:
            req = urllib.request.Request(BASE, data=body,
                headers={"api-subscription-key":K, "Content-Type":"application/json"})
            with urllib.request.urlopen(req, timeout=180) as r:
                return json.load(r)["usage"]["prompt_tokens"]
        except Exception as e:
            if a == tries-1: return None
            time.sleep(1.5*(a+1) + random.random())

random.seed(11)
sent = {}
for lang, code in LANGS.items():
    lines = [l.strip() for l in io.open(f"{CORP}/{code}.devtest", encoding="utf-8") if l.strip()]
    idx = sorted(random.Random(7).sample(range(len(lines)), N))   # same indices -> parallel text
    sent[lang] = [lines[i] for i in idx]

over = {m: ptok(m, "x") for m in MODELS}
print("template overhead:", over, flush=True)

jobs = [(m, lang, i, t) for m in MODELS for lang, ts in sent.items() for i, t in enumerate(ts)]
print(f"{len(jobs)} calls", flush=True)
res = {}
def run(j):
    m, lang, i, t = j
    return (m, lang, i, len(t), ptok(m, t))
with ThreadPoolExecutor(max_workers=6) as ex:
    for n, row in enumerate(ex.map(run, jobs), 1):
        res[(row[0], row[1], row[2])] = row
        if n % 150 == 0: print(f"  {n}/{len(jobs)}", flush=True)

recs = []
for (m, lang, i), (_, _, _, nchars, pt) in res.items():
    if pt is None or over.get(m) is None: continue
    recs.append({"model":m, "language":lang, "idx":i, "chars":nchars,
                 "tokens": pt - (over[m]-1)})
json.dump({"overhead":over, "n_per_lang":N, "records":recs}, io.open(OUT,"w"), indent=1)
print(f"wrote {len(recs)} records -> {OUT}")
