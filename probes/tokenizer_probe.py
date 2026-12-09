"""Measure tokenizer efficiency per language across Token Factory models.

Sends the same text to each model with max_tokens=1 and reads prompt_tokens.
Cost is negligible (a few hundred input tokens per call, one output token).
Tokens-per-character is the comparable quantity; fewer tokens for the same
meaning is a structural cost advantage that pricing cannot fake.
"""
import io, json, sys, urllib.request, urllib.error

BASE = "https://api.sarvam.ai/v2/chat/completions"
MODELS = ["sarvam-105b", "glm5.3-flash", "gemma4", "deepseekv4.1-flash-1017", "qwen38-27b"]

# Same meaning in each row, so token counts are comparable across languages.
TEXTS = {
 "english": "The customer says the refund has not arrived even after fifteen days. "
            "He has already contacted the bank twice and wants the money returned today.",
 "hindi":   "ग्राहक कह रहा है कि पंद्रह दिन बाद भी उसका पैसा वापस नहीं आया है। "
            "वह दो बार बैंक से बात कर चुका है और आज ही अपना पैसा वापस चाहता है।",
 "hinglish":"Customer bol raha hai ki pandrah din baad bhi uska paisa refund nahi aaya hai. "
            "Woh do baar bank se baat kar chuka hai aur aaj hi apna paisa wapas chahta hai.",
 "marathi": "ग्राहक म्हणतो की पंधरा दिवसांनंतरही त्यांना पैसे परत मिळाले नाहीत. "
            "त्याने दोन वेळा बँकेशी संपर्क केला आहे आणि आजच पैसे परत हवे आहेत.",
 "tamil":   "வாடிக்கையாளர் பதினைந்து நாட்கள் கழித்தும் பணம் திரும்ப வரவில்லை என்கிறார். "
            "அவர் இரண்டு முறை வங்கியை தொடர்பு கொண்டார், இன்றே பணம் திருமப வேண்டும்.",
}

def key():
    for line in io.open(".env", encoding="utf-8"):
        if line.strip().startswith("SARVAM_API_KEY="):
            return line.strip().split("=", 1)[1].strip().strip('"').strip("'")
    sys.exit("no SARVAM_API_KEY in .env")

def prompt_tokens(k, model, text):
    body = json.dumps({"model": model,
                       "messages": [{"role": "user", "content": text}],
                       "temperature": 0, "max_tokens": 1}).encode()
    req = urllib.request.Request(BASE, data=body,
          headers={"api-subscription-key": k, "Content-Type": "application/json"})
    d = json.load(urllib.request.urlopen(req, timeout=120))
    return d["usage"]["prompt_tokens"]

def main():
    k = key()
    # Calibrate the fixed chat-template overhead with an empty-ish message.
    base = {}
    for m in MODELS:
        try:
            base[m] = prompt_tokens(k, m, "x")
        except Exception as e:
            print(f"skip {m}: {type(e).__name__}", file=sys.stderr)
    rows = {}
    for lang, text in TEXTS.items():
        rows[lang] = {}
        for m in base:
            try:
                # subtract template overhead and the single "x" token
                rows[lang][m] = prompt_tokens(k, m, text) - (base[m] - 1)
            except Exception as e:
                rows[lang][m] = None
    ms = list(base)
    print(f"{'language':10s} {'chars':>6s} " + " ".join(f"{m[:13]:>13s}" for m in ms))
    for lang, text in TEXTS.items():
        cells = " ".join(
            (f"{rows[lang][m]:>13d}" if rows[lang].get(m) is not None else f"{'err':>13s}")
            for m in ms)
        print(f"{lang:10s} {len(text):>6d} {cells}")
    print("\ntokens per character (lower is cheaper for the same meaning)")
    print(f"{'language':10s} " + " ".join(f"{m[:13]:>13s}" for m in ms))
    for lang, text in TEXTS.items():
        cells = " ".join(
            (f"{rows[lang][m]/len(text):>13.3f}" if rows[lang].get(m) else f"{'err':>13s}")
            for m in ms)
        print(f"{lang:10s} {cells}")
    print("\nratio to sarvam-105b (>1 means the other model needs MORE tokens)")
    print(f"{'language':10s} " + " ".join(f"{m[:13]:>13s}" for m in ms))
    for lang in TEXTS:
        s = rows[lang].get("sarvam-105b")
        cells = " ".join(
            (f"{rows[lang][m]/s:>13.2f}" if s and rows[lang].get(m) else f"{'err':>13s}")
            for m in ms)
        print(f"{lang:10s} {cells}")
    io.open("tokenizer.json", "w", encoding="utf-8").write(
        json.dumps({"overhead": base, "tokens": rows,
                    "chars": {l: len(t) for l, t in TEXTS.items()}},
                   ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()
