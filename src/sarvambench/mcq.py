"""Scoring for multiple-choice evaluations (Global-MMLU).

Every accuracy number in this repository depends on `extract_choice`, so it is
kept small, pure and directly tested. The rule is deliberately strict in one
direction: a reply that never commits to a letter scores as wrong rather than
being silently dropped, because dropping non-committal replies would flatter any
model that hedges.
"""
import re

LETTERS = "ABCD"

# "Answer: B", "answer - (b)", "**Answer:** C"
_LABELLED = re.compile(r"answer\s*\**\s*[:\-]?\s*\(?\s*([ABCD])\s*\)?", re.I)
# a bare letter standing alone as a token, not part of a word
_BARE = re.compile(r"(?<![0-9A-Za-z])([ABCD])(?![0-9A-Za-z])")


def extract_choice(text):
    """Return 'A'..'D', or None if the reply never commits to one.

    Prefers an explicit `Answer: X` label and takes the LAST such label, since a
    reasoning model often restates the options before concluding. Falls back to
    the last standalone letter. Returns None for empty or letterless replies.
    """
    if not text:
        return None
    hits = _LABELLED.findall(text)
    if hits:
        return hits[-1].upper()
    hits = _BARE.findall(text)
    if hits:
        return hits[-1].upper()
    return None


def is_correct(text, gold):
    """True only if the reply commits to exactly the gold letter."""
    if gold is None or str(gold).upper() not in LETTERS:
        raise ValueError(f"gold must be one of {LETTERS!r}, got {gold!r}")
    return extract_choice(text) == str(gold).upper()
