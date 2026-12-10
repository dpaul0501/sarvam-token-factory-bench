"""Score the Global-MMLU artefact and report intervals and paired tests.

Scores are re-derived from the stored replies with the tested extractor rather
than trusting the field the runner wrote, and the two are compared so any
divergence is visible instead of silent.
"""
import io, json, math, os, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
from sarvambench.mcq import extract_choice
from sarvambench.stats import wilson, holm_bonferroni

ARMS = ["s105b-reason", "s105b-noreason", "gemma4", "glm53-flash", "dsv41-flash"]
LANGS = ["English", "Hindi", "Telugu"]


def load(path):
    recs = [json.loads(l) for l in io.open(path, encoding="utf-8")]
    disagree = 0
    for r in recs:
        pred = extract_choice(r.get("text"))
        r["pred_rescored"] = pred
        r["correct_rescored"] = (pred == r.get("gold")) and pred is not None
        if bool(r.get("correct")) != r["correct_rescored"]:
            disagree += 1
    return recs, disagree


def cell(recs, arm, lang):
    return {r["sample_id"]: r for r in recs
            if r["arm"] == arm and r["language"] == lang}


def mcnemar_exact_pair(d1, d2, field="correct_rescored"):
    ids = set(d1) & set(d2)
    b = sum(1 for i in ids if d1[i][field] and not d2[i][field])
    c = sum(1 for i in ids if d2[i][field] and not d1[i][field])
    n = b + c
    if n == 0:
        return b, c, 1.0
    k = min(b, c)
    p = 2 * sum(math.comb(n, i) for i in range(k + 1)) / (2 ** n)
    return b, c, min(1.0, p)


def main(path):
    recs, disagree = load(path)
    print(f"records: {len(recs)}   re-scoring disagreements with runner: {disagree}\n")

    print("ACCURACY   value [Wilson 95%]   n items\n")
    print(f"{'arm':<16}" + "".join(f"{l:>24}" for l in LANGS))
    acc = {}
    for arm in ARMS:
        row = f"{arm:<16}"
        for lang in LANGS:
            c = cell(recs, arm, lang)
            n = len(c)
            k = sum(1 for r in c.values() if r["correct_rescored"])
            acc[(arm, lang)] = (k, n)
            lo, hi = wilson(k, n) if n else (0.0, 0.0)
            row += f"{100*k/max(n,1):>6.1f}% [{100*lo:4.1f},{100*hi:4.1f}] n={n:<3}".rjust(24)
        print(row)

    print("\n\nvs s105b-reason, same language, same items (exact McNemar)\n")
    fam = []
    for lang in LANGS:
        base = cell(recs, "s105b-reason", lang)
        for arm in ARMS[1:]:
            b, c, p = mcnemar_exact_pair(base, cell(recs, arm, lang))
            fam.append([lang, arm, b, c, p])
    for row, adj in zip(fam, holm_bonferroni([f[4] for f in fam])):
        lang, arm, b, c, p = row
        print(f"  {lang:<8} vs {arm:<16} b={b:<3} c={c:<3} p={p:.4f} holm={adj:.4f}"
              f"  {'DIFFERENCE' if adj < 0.05 else 'no difference detected'}")

    print("\n\nEnglish -> Indic on identical items, within arm\n")
    fam2 = []
    for arm in ARMS:
        e = cell(recs, arm, "English")
        for lang in LANGS[1:]:
            b, c, p = mcnemar_exact_pair(e, cell(recs, arm, lang))
            ke, ne = acc[(arm, "English")]
            kl, nl = acc[(arm, lang)]
            fam2.append([arm, lang, 100*ke/max(ne,1) - 100*kl/max(nl,1), b, c, p])
    for row, adj in zip(fam2, holm_bonferroni([f[5] for f in fam2])):
        arm, lang, drop, b, c, p = row
        print(f"  {arm:<16} ->{lang:<8} drop {drop:>5.1f}pp  b={b:<3} c={c:<3} "
              f"p={p:.4f} holm={adj:.4f}  {'SIGNIFICANT' if adj < 0.05 else 'ns'}")

    print("\n\nOPERATIONAL\n")
    for arm in ARMS:
        s = [r for r in recs if r["arm"] == arm]
        err = sum(1 for r in s if r.get("error"))
        unc = sum(1 for r in s if r["pred_rescored"] is None and not r.get("error"))
        trunc = sum(1 for r in s if r.get("finish") == "length")
        rc = [r.get("reasoning_chars") or 0 for r in s]
        ct = [r.get("completion_tokens") or 0 for r in s]
        print(f"  {arm:<16} n={len(s):<4} errors={err:<3} no_letter={unc:<3} "
              f"truncated={trunc:<3} mean_reasoning_chars={sum(rc)/max(len(rc),1):>6.0f} "
              f"mean_completion_tokens={sum(ct)/max(len(ct),1):>6.0f}")


if __name__ == "__main__":
    main(sys.argv[1])
