import io, json, sys, collections
recs=[json.loads(l) for l in io.open(sys.argv[1],encoding="utf-8")]
# Rs per 1M: input, cached_input, output. List prices verified against
# https://www.sarvam.ai/pricing on 2026-12-11; GST excluded.
P={"s105b-reason":(10,0.25,25),"s105b-noreason":(10,0.25,25),"gemma4":(35,10,90),
   "glm53-flash":(13.5,2.5,45),"dsv41-flash":(25,0.5,105)}
LANGS=["English","Hindi","Telugu"]
print(f"{'arm':<16}{'lang':<9}{'acc%':>7}{'in_tok':>8}{'out_tok':>8}"
      f"{'Rs/question':>13}{'Rs/correct':>12}")
print("-"*74)
rows={}
for arm in P:
    for L in LANGS:
        s=[r for r in recs if r["arm"]==arm and r["language"]==L and not r.get("error")]
        n=len(s); ok=sum(1 for r in s if r.get("correct"))
        pin=sum(r.get("prompt_tokens") or 0 for r in s)
        cach=sum(r.get("cached") or 0 for r in s)
        pout=sum(r.get("completion_tokens") or 0 for r in s)
        i,c,o=P[arm]
        cost=((pin-cach)*i + cach*c + pout*o)/1e6
        rows[(arm,L)]=(ok/n, cost/n, cost/max(ok,1))
        print(f"{arm:<16}{L:<9}{100*ok/n:>7.1f}{pin/n:>8.0f}{pout/n:>8.0f}"
              f"{cost/n:>13.5f}{cost/max(ok,1):>12.5f}")
print("\nRs per CORRECT answer, ratio vs the cheapest arm in that language\n")
print(f"{'arm':<16}" + "".join(f"{L:>12}" for L in LANGS))
for arm in P:
    print(f"{arm:<16}" + "".join(
        f"{rows[(arm,L)][2]/min(rows[(a,L)][2] for a in P):>12.1f}x" for L in LANGS))
