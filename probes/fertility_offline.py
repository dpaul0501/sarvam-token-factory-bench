import sys, json, statistics
from tokenizers import Tokenizer

TOKDIR, CORP = sys.argv[1], sys.argv[2]
TOKS = {
 "sarvam-105b":   "sarvamai_sarvam-105b.tokenizer.json",
 "gemma-3-27b":   "unsloth_gemma-3-27b-it.tokenizer.json",
 "qwen3-32b":     "Qwen_Qwen3-32B.tokenizer.json",
 "deepseek-v3.1": "deepseek-ai_DeepSeek-V3.1.tokenizer.json",
 "glm-4.5-air":   "zai-org_GLM-4.5-Air.tokenizer.json",
}
LANGS = {
 "English":"eng_Latn","Hindi":"hin_Deva","Marathi":"mar_Deva","Bengali":"ben_Beng",
 "Tamil":"tam_Taml","Telugu":"tel_Telu","Kannada":"kan_Knda","Malayalam":"mal_Mlym",
 "Gujarati":"guj_Gujr","Punjabi":"pan_Guru","Odia":"ory_Orya","Assamese":"asm_Beng",
 "Urdu":"urd_Arab",
}
tk = {n: Tokenizer.from_file(f"{TOKDIR}/{f}") for n, f in TOKS.items()}
out = {}
for lang, code in LANGS.items():
    lines = [l.strip() for l in open(f"{CORP}/{code}.devtest", encoding="utf-8") if l.strip()]
    chars = sum(len(l) for l in lines)
    words = sum(len(l.split()) for l in lines)
    row = {"n_sentences": len(lines), "chars": chars, "words": words}
    for n, t in tk.items():
        enc = t.encode_batch(lines, add_special_tokens=False)
        tot = sum(len(e.ids) for e in enc)
        row[n] = {"tokens": tot,
                  "tok_per_char": tot / chars,
                  "tok_per_word": tot / words,
                  "median_tok_per_sentence": statistics.median(len(e.ids) for e in enc)}
    out[lang] = row
json.dump(out, open("fertility.json", "w"), indent=1)

print(f"{'language':<11}" + "".join(f"{n:>15}" for n in TOKS) + "   n")
print("-" * (11 + 15*len(TOKS) + 5))
for lang, r in out.items():
    print(f"{lang:<11}" + "".join(f"{r[n]['tokens']:>15,}" for n in TOKS) + f"{r['n_sentences']:>5}")
print()
print("tokens per character (lower is cheaper)")
print(f"{'language':<11}" + "".join(f"{n:>15}" for n in TOKS))
base = "sarvam-105b"
for lang, r in out.items():
    print(f"{lang:<11}" + "".join(f"{r[n]['tok_per_char']:>15.4f}" for n in TOKS))
print()
print(f"ratio vs {base} (how many x more tokens for the same text)")
print(f"{'language':<11}" + "".join(f"{n:>15}" for n in TOKS))
for lang, r in out.items():
    print(f"{lang:<11}" + "".join(f"{r[n]['tokens']/r[base]['tokens']:>15.2f}" for n in TOKS))
