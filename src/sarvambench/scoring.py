"""Deterministic scoring. No LLM judging.

A response either passes a mechanical check or it does not. Check types:

  json_subset  -- parse a JSON object and compare the required fields
  regex        -- search the response for a pattern
  exact_token  -- the answer must appear as a whole token (word boundaries),
                  and the response must be short enough that it is an answer
                  rather than an essay that happens to contain the digits

`exact_token` replaces the original `contains_all`, which accepted any text
containing the expected substring. With numbered filler lines in the long
documents that made 5 of 10 long-context checks unsound. See docs/CODE-AUDIT.md
defect 1.
"""
import json
import re

MAX_ANSWER_CHARS = 200


def extract_json_object(text):
    """First balanced JSON object in the text, tolerating markdown fences."""
    text = re.sub(r"^\s*```(?:json)?\s*$|^\s*```\s*$", "", text.strip(), flags=re.M)
    depth, start = 0, None
    for i, ch in enumerate(text):
        if ch == "{":
            if depth == 0:
                start = i
            depth += 1
        elif ch == "}":
            if depth == 0:
                continue
            depth -= 1
            if depth == 0 and start is not None:
                try:
                    return json.loads(text[start:i + 1])
                except json.JSONDecodeError:
                    start = None
    return None


def values_equal(got, want):
    """Compare a model's value to an expected value.

    Booleans compare as booleans. Numbers compare numerically so {"result":"4"}
    satisfies 4. Everything else compares as case-folded stripped text.
    isinstance(True, int) is True in Python, hence the explicit bool guards.
    """
    if isinstance(want, bool) or isinstance(got, bool):
        if got is None:
            return False
        if isinstance(got, str):
            low = got.strip().lower()
            if low in ("true", "yes"):
                got = True
            elif low in ("false", "no"):
                got = False
            else:
                return False
        return bool(got) == bool(want)
    if isinstance(want, (int, float)):
        try:
            return float(got) == float(want)
        except (TypeError, ValueError):
            return False
    return str(got).strip().lower() == str(want).strip().lower()


def _token_present(text, value):
    """True if `value` appears delimited by non-alphanumerics on both sides."""
    return re.search(r"(?<![0-9A-Za-z])" + re.escape(str(value)) + r"(?![0-9A-Za-z])",
                     text) is not None


def score(task, text):
    """True if the response satisfies the task's check."""
    if not text or not text.strip():
        return False
    check = task["check"]
    kind = check["type"]

    if kind == "exact_token":
        # An answer, not an essay that happens to contain the digits.
        if len(text.strip()) > check.get("max_chars", MAX_ANSWER_CHARS):
            return False
        return all(_token_present(text, v) for v in check["values"])

    if kind == "regex":
        return re.search(check["pattern"], text) is not None

    if kind == "json_subset":
        obj = extract_json_object(text)
        if obj is None:
            return False
        return all(k in obj and values_equal(obj[k], v)
                   for k, v in check["expected"].items())

    raise ValueError(f"unknown check type: {kind}")
