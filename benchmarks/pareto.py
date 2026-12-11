import io, json, sys
recs=[json.loads(l) for l in io.open(sys.argv[1],encoding="utf-8")]
P={"s105b-reason":(10,0.25,25),"s105b-noreason":(10,0.25,25),"gemma4":(35,10,90),
   "glm53-flash":(13.5,2.5,45),"dsv41-flash":(25,0.5,105)}
for L in ["English","Hindi","Telugu"]:
    pts={}
    for arm in P:
        s=[r for r in recs if r["arm"]==arm and r["language"]==L and not r.get("error")]
        ok=sum(1 for r in s if r.get("correct")); n=len(s)
        i,c,o=P[arm]
        pin=sum(r.get("prompt_tokens") or 0 for r in s); cach=sum(r.get("cached") or 0 for r in s)
        pout=sum(r.get("completion_tokens") or 0 for r in s)
        cost=((pin-cach)*i+cach*c+pout*o)/1e6
        pts[arm]=(100*ok/n, cost/max(ok,1))
    print(f"\n{L}")
    for a,(acc,cpc) in sorted(pts.items(), key=lambda kv: kv[1][1]):
        # dominated if another arm is at least as accurate AND no more expensive
        dom=[b for b,(a2,c2) in pts.items()
             if b!=a and a2>=acc and c2<=cpc and (a2>acc or c2<cpc)]
        tag="FRONTIER" if not dom else "dominated by " + ", ".join(dom)
        print(f"  {a:<16} {acc:>5.1f}%  Rs{cpc:.5f}/correct   {tag}")
