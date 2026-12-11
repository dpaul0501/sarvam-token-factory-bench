import json, io, sys, collections
d = json.load(io.open(sys.argv[1], encoding="utf-8"))
MODELS = ["sarvam-105b","gemma4","qwen38-27b","deepseekv4.1-flash-1017","glm5.3-flash"]
LANGS = ["English","Hindi","Marathi","Tamil","Telugu","Odia"]
PRICE = {"sarvam-105b":10.0,"gemma4":35.0,"qwen38-27b":18.0,
         "deepseekv4.1-flash-1017":25.0,"glm5.3-flash":13.5}
by = {(r["model"], r["language"], r["idx"]): r for r in d["records"]}
print("PAIRED on the items every model answered\n")
out = {}
for L in LANGS:
    idxs = sorted(set.intersection(*[
        {k[2] for k in by if k[0] == m and k[1] == L} for m in MODELS]))
    out[L] = {"n": len(idxs)}
    for m in MODELS:
        tok = sum(by[(m, L, i)]["tokens"] for i in idxs)
        ch  = sum(by[(m, L, i)]["chars"]  for i in idxs)
        out[L][m] = {"tokens": tok, "chars": ch, "tpc": tok/ch}
print(f"{'language':<10}{'n':>4}" + "".join(f"{m.split('-')[0][:11]:>13}" for m in MODELS))
print("-"*(14+13*len(MODELS)))
print("ratio of tokens vs sarvam-105b, identical sentences")
for L in LANGS:
    b = out[L]["sarvam-105b"]["tokens"]
    print(f"{L:<10}{out[L]['n']:>4}" + "".join(f"{out[L][m]['tokens']/b:>13.2f}" for m in MODELS))
print("\ntokens per character")
for L in LANGS:
    print(f"{L:<10}{out[L]['n']:>4}" + "".join(f"{out[L][m]['tpc']:>13.4f}" for m in MODELS))
print("\ninput cost, Rs per 1M characters (list input price x measured tokens/char)")
print(f"{'language':<10}{'n':>4}" + "".join(f"{m.split('-')[0][:11]:>13}" for m in MODELS) + "    spread")
for L in LANGS:
    cs = {m: out[L][m]['tpc']*PRICE[m] for m in MODELS}
    print(f"{L:<10}{out[L]['n']:>4}" + "".join(f"{cs[m]:>13.2f}" for m in MODELS)
          + f"{max(cs.values())/min(cs.values()):>10.1f}x")
json.dump(out, io.open("fert_paired.json","w"), indent=1)
