"""Tokenizer fertility aggregation.

Rate limits make some probe cells incomplete. Comparing a sum over one model's
successful sentences against a sum over a different model's successful sentences
is not a comparison, so aggregation is always restricted to the sentences every
model in the comparison returned.
"""


def paired_indices(records, models, language):
    """Sentence indices present for EVERY model in `models`, for one language."""
    sets = []
    for m in models:
        sets.append({r["idx"] for r in records
                     if r["model"] == m and r["language"] == language})
    if not sets:
        return []
    return sorted(set.intersection(*sets))


def paired_aggregate(records, models, language):
    """Tokens, characters and tokens-per-character per model on shared sentences.

    Returns {"n": int, "<model>": {"tokens","chars","tok_per_char"}}.
    """
    idxs = paired_indices(records, models, language)
    keep = set(idxs)
    out = {"n": len(idxs)}
    for m in models:
        rs = [r for r in records
              if r["model"] == m and r["language"] == language and r["idx"] in keep]
        tok = sum(r["tokens"] for r in rs)
        ch = sum(r["chars"] for r in rs)
        out[m] = {"tokens": tok, "chars": ch,
                  "tok_per_char": (tok / ch) if ch else None}
    return out


def cost_per_1m_chars(tok_per_char, price_per_1m_input):
    """Rupees per million characters of input at a list per-million-token rate."""
    if tok_per_char is None:
        return None
    return tok_per_char * price_per_1m_input
