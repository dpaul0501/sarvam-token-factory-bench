"""Paired aggregation. Guards against comparing different sentence subsets."""
from sarvambench.fertility import paired_indices, paired_aggregate, cost_per_1m_chars

REC = [
    # model a has sentences 0,1,2 ; model b is missing sentence 1 (rate limited)
    {"model": "a", "language": "Hindi", "idx": 0, "tokens": 10, "chars": 40},
    {"model": "a", "language": "Hindi", "idx": 1, "tokens": 90, "chars": 40},
    {"model": "a", "language": "Hindi", "idx": 2, "tokens": 10, "chars": 40},
    {"model": "b", "language": "Hindi", "idx": 0, "tokens": 20, "chars": 40},
    {"model": "b", "language": "Hindi", "idx": 2, "tokens": 20, "chars": 40},
]


def test_paired_indices_is_the_intersection():
    assert paired_indices(REC, ["a", "b"], "Hindi") == [0, 2]


def test_aggregate_drops_unpaired_sentence():
    agg = paired_aggregate(REC, ["a", "b"], "Hindi")
    assert agg["n"] == 2
    # sentence 1 (90 tokens) must be excluded from a, or the ratio is nonsense
    assert agg["a"]["tokens"] == 20
    assert agg["b"]["tokens"] == 40
    assert agg["b"]["tokens"] / agg["a"]["tokens"] == 2.0


def test_unpaired_sum_would_have_lied():
    # the bug this guards: summing all of a's sentences gives 110 vs 40,
    # making b look CHEAPER than a when per-sentence it is twice as expensive
    all_a = sum(r["tokens"] for r in REC if r["model"] == "a")
    all_b = sum(r["tokens"] for r in REC if r["model"] == "b")
    assert all_b / all_a < 1.0
    agg = paired_aggregate(REC, ["a", "b"], "Hindi")
    assert agg["b"]["tokens"] / agg["a"]["tokens"] > 1.0


def test_tokens_per_char():
    agg = paired_aggregate(REC, ["a", "b"], "Hindi")
    assert agg["a"]["tok_per_char"] == 20 / 80


def test_empty_language_is_safe():
    agg = paired_aggregate(REC, ["a", "b"], "Tamil")
    assert agg["n"] == 0
    assert agg["a"]["tok_per_char"] is None


def test_cost_per_1m_chars():
    assert cost_per_1m_chars(0.25, 10.0) == 2.5
    assert cost_per_1m_chars(None, 10.0) is None
