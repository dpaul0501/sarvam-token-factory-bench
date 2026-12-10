"""Independent Global-MMLU check on Sarvam Token Factory.

Same items in every language (aligned sample_id), same prompt, temperature 0.
Writes one JSONL record per request including the raw reply, so every score
can be re-derived from the artefact.
"""
import io, json, os, random, sys, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor
import pyarrow.parquet as pq

ENV, BENCHDIR, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
N_ITEMS = int(os.environ.get("N_ITEMS", "120"))
BASE = "https://api.sarvam.ai/v2/chat/completions"
LANGS = {"English": "en", "Hindi": "hi", "Telugu": "te"}
ARMS = {
 "s105b-reason":   {"model": "sarvam-105b", "max_tokens": 6000},
 "s105b-noreason": {"model": "sarvam-105b", "max_tokens": 512,
                    "extra": {"reasoning_effort": "none"}},
 "gemma4":         {"model": "gemma4", "max_tokens": 512},
 "glm53-flash":    {"model": "glm5.3-flash", "max_tokens": 6000},
 "dsv41-flash":    {"model": "deepseekv4.1-flash-1017", "max_tokens": 6000},
}
INSTR = ("Answer this multiple-choice question. Reply with exactly one letter: "
         "A, B, C or D. Put it on the last line in the form `Answer: X`.")

def key():
    for line in io.open(ENV, encoding="utf-8"):
        if line.strip().startswith("SARVAM_API_KEY="):
            return line.strip().split("=", 1)[1].strip().strip('"').strip("'")
    sys.exit("no SARVAM_API_KEY")
K = key()

# ---- items: stratify across all 57 subjects, identical sample_ids per language
en = pq.read_table(f"{BENCHDIR}/gmmlu_en.parquet").to_pylist()
by_subj = {}
for r in en:
    by_subj.setdefault(r["subject"], []).append(r["sample_id"])
rng = random.Random(20261211)
subjects = sorted(by_subj)
per = max(1, N_ITEMS // len(subjects))
chosen = []
for s in subjects:
    ids = sorted(by_subj[s])
    chosen += rng.sample(ids, min(per, len(ids)))
rng.shuffle(chosen)
chosen = sorted(chosen[:N_ITEMS])

tables = {}
for lang, code in LANGS.items():
    rows = pq.read_table(f"{BENCHDIR}/gmmlu_{code}.parquet").to_pylist()
    tables[lang] = {r["sample_id"]: r for r in rows}
items = [i for i in chosen if all(i in tables[l] for l in LANGS)]
print(f"{len(items)} items x {len(LANGS)} languages x {len(ARMS)} arms "
      f"= {len(items)*len(LANGS)*len(ARMS)} requests", flush=True)

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
from sarvambench.mcq import extract_choice as extract   # tested in tests/test_mcq.py

def call(arm, prompt):
    c = ARMS[arm]
    body = {"model": c["model"], "temperature": 0, "max_tokens": c["max_tokens"],
            "messages": [{"role": "user", "content": prompt}]}
    body.update(c.get("extra", {}))
    data = json.dumps(body).encode()
    for a in range(7):
        try:
            req = urllib.request.Request(BASE, data=data,
                  headers={"api-subscription-key": K, "Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=300) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if a == 6: return {"_error": f"HTTPError {e.code}"}
            wait = 0
            try: wait = float(e.headers.get("Retry-After") or 0)
            except Exception: wait = 0
            time.sleep(max(wait, min(2 ** a, 45)) + random.random())
        except Exception as e:
            if a == 6: return {"_error": f"{type(e).__name__}: {e}"}
            time.sleep(min(2 ** a, 45) + random.random())

def job(t):
    arm, lang, sid = t
    r = tables[lang][sid]
    prompt = (f"{INSTR}\n\n{r['question']}\n\n"
              f"A. {r['option_a']}\nB. {r['option_b']}\n"
              f"C. {r['option_c']}\nD. {r['option_d']}")
    d = call(arm, prompt)
    rec = {"arm": arm, "language": lang, "sample_id": sid,
           "subject": r["subject"], "gold": r["answer"]}
    if "_error" in d:
        rec.update(error=d["_error"], pred=None, correct=None); return rec
    ch = (d.get("choices") or [{}])[0]
    msg = ch.get("message", {}) or {}
    text = msg.get("content") or ""
    reasoning = msg.get("reasoning_content") or ""
    u = d.get("usage", {}) or {}
    pred = extract(text)
    rec.update(pred=pred, correct=(pred == r["answer"]) if pred else False,
               finish=ch.get("finish_reason"), text=text,
               reasoning_chars=len(reasoning),
               prompt_tokens=u.get("prompt_tokens"),
               completion_tokens=u.get("completion_tokens"),
               cached=(u.get("prompt_tokens_details") or {}).get("cached_tokens"))
    return rec

jobs = [(a, l, i) for a in ARMS for l in LANGS for i in items]
rng.shuffle(jobs)                      # break arm-ordering cache confound
recs = []
with io.open(OUT, "w", encoding="utf-8") as fh, ThreadPoolExecutor(max_workers=4) as ex:
    for n, rec in enumerate(ex.map(job, jobs), 1):
        recs.append(rec); fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
        if n % 150 == 0: print(f"  {n}/{len(jobs)}", flush=True)

print(f"\nwrote {len(recs)} -> {OUT}\n")
for arm in ARMS:
    for lang in LANGS:
        s = [r for r in recs if r["arm"] == arm and r["language"] == lang]
        ok = sum(1 for r in s if r.get("correct"))
        err = sum(1 for r in s if r.get("error"))
        unp = sum(1 for r in s if r.get("pred") is None and not r.get("error"))
        print(f"  {arm:<15} {lang:<8} {ok:>3}/{len(s):<4} "
              f"{100*ok/max(len(s),1):>5.1f}%  errors={err} unparsed={unp}")
