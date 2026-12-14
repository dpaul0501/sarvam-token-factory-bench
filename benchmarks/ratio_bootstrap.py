import io,json,random
recs=[json.loads(l) for l in io.open('data/results-2026-12-09-six-arm.jsonl',encoding='utf-8')]
P={"s105b-noreason":(10,0.25,25),"dsv41-flash":(25,0.5,105)}
# Pair by task_id so the bootstrap resamples TASKS, not independent requests.
by={}
for r in recs:
    if r["provider"] in P and not r.get("error"):
        by.setdefault(r["task_id"],{})[r["provider"]]=r
tasks=[t for t,d in by.items() if len(d)==2]
print("paired tasks:",len(tasks))
def ratio(sample,mode):
    tot={}; ok={}
    for arm in P:
        i,c,o=P[arm]
        pin=sum(by[t][arm]["prompt_tokens"] or 0 for t in sample)
        pout=sum(by[t][arm]["completion_tokens"] or 0 for t in sample)
        tot[arm]=(pin*(i if mode=="nocache" else c)+pout*o)/1e6
        ok[arm]=sum(1 for t in sample if by[t][arm]["success"])
    a=tot["s105b-noreason"]/max(ok["s105b-noreason"],1)
    b=tot["dsv41-flash"]/max(ok["dsv41-flash"],1)
    return b/a
random.seed(20261214)
for mode in ("nocache","fullcache"):
    point=ratio(tasks,mode)
    bs=sorted(ratio([random.choice(tasks) for _ in tasks],mode) for _ in range(5000))
    print(f"{mode:10s} {point:.2f}x  95% CI [{bs[125]:.2f}, {bs[4875]:.2f}]")
