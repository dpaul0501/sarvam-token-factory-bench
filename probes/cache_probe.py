"""Cache probe with a mechanism test and a pre-registered validity gate.

The 2026-11-30 probe failed: the unique-prefix cold control billed nearly the
same cached tokens as the warm arm. Hypothesis: prefix caching keys on LEADING
tokens, and the old cold docs shared a leading header plus filler drawn from one
small pool, so the shared head cached regardless.

Three arms separate the mechanisms:
  warm          identical document every call            -> expect high cached share
  cold_head     128 random hex chars at position 0        -> expect ~0 if prefix-keyed
  cold_tail     shared head, random block at the END      -> high if prefix-keyed

Validity gate (ANALYSIS-PLAN.md section 6): cold_head cached/prompt < 0.10.
If the gate fails, no cache claim is published.
"""
import io, json, os, random, sys, time, urllib.request

BASE = "https://api.sarvam.ai/v2/chat/completions"
ARMS = {
    "s105b-noreason": ("sarvam-105b", {"reasoning_effort": "none"}),
    "glm53-flash":    ("glm5.3-flash", {}),
    "dsv41-flash":    ("deepseekv4.1-flash-1017", {}),
}
REPEATS = int(os.environ.get("REPEATS", "8"))
FILLER = ("Employees must submit reimbursement claims within thirty days of travel. "
          "Managers approve claims above the stated threshold in writing. "
          "Finance reconciles all approved claims at the close of each quarter. "
          "Unapproved claims lapse and cannot be reinstated after the quarter closes. ")

def key():
    for line in io.open(".env", encoding="utf-8"):
        if line.strip().startswith("SARVAM_API_KEY="):
            return line.strip().split("=", 1)[1].strip().strip('"').strip("'")
    sys.exit("no SARVAM_API_KEY in .env")

def doc(target_chars=32000):
    body = (FILLER * (target_chars // len(FILLER) + 1))[:target_chars]
    return "POLICY HANDBOOK (INTERNAL)\n\n" + body

SHARED = doc()
FACT = "\n\nThe reimbursement threshold requiring written approval is 47,500 rupees.\n"
Q = "What is the reimbursement threshold requiring written approval? Answer with the number only."

def build(mode, rng):
    noise = "%032x" % rng.getrandbits(128)
    noise = (noise * 4)[:128]
    if mode == "warm":
        return SHARED + FACT + Q
    if mode == "cold_head":
        return noise + "\n" + SHARED + FACT + Q          # entropy at position 0
    if mode == "cold_tail":
        return SHARED + FACT + "\n" + noise + "\n" + Q   # entropy at the end
    raise ValueError(mode)

def call(k, model, extra, text):
    body = {"model": model, "messages": [{"role": "user", "content": text}],
            "temperature": 0, "max_tokens": 32}
    body.update(extra)
    req = urllib.request.Request(BASE, data=json.dumps(body).encode(),
          headers={"api-subscription-key": k, "Content-Type": "application/json"})
    t = time.perf_counter()
    d = json.load(urllib.request.urlopen(req, timeout=300))
    u = d["usage"]
    det = u.get("prompt_tokens_details") or {}
    return {"latency_s": round(time.perf_counter() - t, 4),
            "prompt_tokens": u.get("prompt_tokens", 0),
            "cached_tokens": det.get("cached_tokens", u.get("cached_tokens", 0)) or 0,
            "completion_tokens": u.get("completion_tokens", 0),
            "text": (d["choices"][0]["message"].get("content") or "")[:60]}

def main():
    k = key()
    out = io.open("cache-probe.jsonl", "w", encoding="utf-8")
    agg = {}
    for arm, (model, extra) in ARMS.items():
        for mode in ("warm", "cold_head", "cold_tail"):
            rng = random.Random(f"{arm}/{mode}/seed7")
            # one priming call so 'warm' has something to hit; not recorded
            try:
                call(k, model, extra, build(mode, random.Random("prime")) if mode != "warm"
                     else build("warm", rng))
            except Exception as e:
                print(f"{arm}/{mode}: prime failed {type(e).__name__}", file=sys.stderr)
            P = C = 0; n = 0; lat = []
            for i in range(REPEATS):
                try:
                    r = call(k, model, extra, build(mode, rng))
                except Exception as e:
                    print(f"{arm}/{mode}#{i}: {type(e).__name__}: {str(e)[:90]}", file=sys.stderr)
                    continue
                r.update(arm=arm, mode=mode, i=i)
                out.write(json.dumps(r) + "\n"); out.flush()
                P += r["prompt_tokens"]; C += r["cached_tokens"]; n += 1
                lat.append(r["latency_s"])
            share = C / P if P else float("nan")
            agg[(arm, mode)] = (n, P, C, share, sorted(lat)[len(lat)//2] if lat else None)
            print(f"{arm:16s} {mode:10s} n={n:2d} prompt={P:7d} cached={C:7d} "
                  f"share={share:6.3f} med_lat={agg[(arm,mode)][4]}")
    out.close()
    print("\n--- VALIDITY GATE (plan section 6): cold_head cached share must be < 0.10 ---")
    ok = True
    for arm in ARMS:
        s = agg.get((arm, "cold_head"), (0,0,0,float('nan'),None))[3]
        verdict = "PASS" if s < 0.10 else "FAIL"
        if s >= 0.10: ok = False
        print(f"  {arm:16s} cold_head share = {s:.3f}  {verdict}")
    print("\n--- MECHANISM: is the cache prefix-keyed? ---")
    for arm in ARMS:
        w = agg.get((arm,"warm"),(0,0,0,float('nan'),None))[3]
        ch = agg.get((arm,"cold_head"),(0,0,0,float('nan'),None))[3]
        ct = agg.get((arm,"cold_tail"),(0,0,0,float('nan'),None))[3]
        print(f"  {arm:16s} warm={w:.3f} cold_head={ch:.3f} cold_tail={ct:.3f}")
    print("\nGATE OVERALL:", "PASS - cache claims permitted" if ok
          else "FAIL - no cache claim may be published")
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main())
