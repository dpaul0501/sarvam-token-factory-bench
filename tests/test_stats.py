"""Statistics verified against hand-computable values."""
import math

import pytest

from sarvambench.stats import (bootstrap_cost_ratio, determinism,
                               holm_bonferroni, majority_vote, mcnemar_exact,
                               percentile, wilcoxon_signed_rank, wilson)


def test_wilson_is_not_degenerate_at_one():
    lo, hi = wilson(30, 30)
    assert hi == 1.0
    assert 0.88 < lo < 0.89          # the normal approximation gives 1.0


def test_wilson_symmetric_at_zero():
    lo, hi = wilson(0, 30)
    assert lo == 0.0
    assert 0.11 < hi < 0.12


def test_wilson_empty():
    assert wilson(0, 0) == (0.0, 0.0)


def test_mcnemar_three_discordant_one_direction():
    voted = {"a": {1: True, 2: True, 3: True}, "b": {1: False, 2: False, 3: False}}
    a_only, b_only, p = mcnemar_exact(voted, "a", "b", [1, 2, 3])
    assert (a_only, b_only) == (3, 0)
    assert p == pytest.approx(0.25)   # 2 * 0.5**3


def test_mcnemar_no_discordant_pairs_is_p_one():
    voted = {"a": {1: True}, "b": {1: True}}
    assert mcnemar_exact(voted, "a", "b", [1])[2] == 1.0


def test_mcnemar_six_discordant_reaches_significance():
    voted = {"a": {i: True for i in range(6)}, "b": {i: False for i in range(6)}}
    assert mcnemar_exact(voted, "a", "b", list(range(6)))[2] < 0.05


def test_wilcoxon_all_positive():
    n, z, p, hl = wilcoxon_signed_rank([1.0] * 10)
    assert n == 10 and z > 2.5 and p < 0.01 and hl == pytest.approx(1.0)


def test_wilcoxon_drops_zero_differences():
    assert wilcoxon_signed_rank([0, 0, 0])[0] == 0


def test_wilcoxon_hodges_lehmann_is_a_median_not_a_mean():
    # one huge outlier must not drag the estimate the way a mean would
    _, _, _, hl = wilcoxon_signed_rank([1, 1, 1, 1, 1000])
    assert hl < 10


def test_holm_is_monotone_and_bounded():
    adj = holm_bonferroni([0.01, 0.04, 0.03])
    assert adj == [pytest.approx(0.03), pytest.approx(0.06), pytest.approx(0.06)]
    assert all(0 <= a <= 1 for a in adj)


def test_percentile_interpolates():
    assert percentile(list(range(1, 10)), 0.5) == 5.0
    assert percentile([], 0.5) is None
    assert percentile([3.0], 0.9) == 3.0


def _records(arm, successes, cost=1.0):
    return [{"arm": arm, "task_id": f"t{i}", "success": s, "cost_inr": cost,
             "ttft_visible_s": 1.0, "prompt_tokens": 10, "cached_tokens": 0}
            for i, s in enumerate(successes)]


def test_majority_vote_needs_a_strict_majority():
    recs = [{"arm": "a", "task_id": "t1", "success": s} for s in (True, True, False)]
    voted, _, _ = majority_vote(recs)
    assert voted["a"]["t1"] is True
    recs = [{"arm": "a", "task_id": "t1", "success": s} for s in (True, False, False)]
    voted, _, _ = majority_vote(recs)
    assert voted["a"]["t1"] is False


def test_determinism_counts_agreeing_cells():
    recs = ([{"arm": "a", "task_id": "t1", "success": True}] * 3
            + [{"arm": "a", "task_id": "t2", "success": True},
               {"arm": "a", "task_id": "t2", "success": False}])
    stable, total = determinism(recs)
    assert (stable, total) == (1, 2)


def test_bootstrap_ratio_of_identical_arms_is_one():
    recs = _records("a", [True] * 10) + _records("b", [True] * 10)
    tasks = sorted({r["task_id"] for r in recs})
    point, lo, hi = bootstrap_cost_ratio(recs, "a", "b", tasks, resamples=500)
    assert point == pytest.approx(1.0)
    assert lo == pytest.approx(1.0) and hi == pytest.approx(1.0)


def test_bootstrap_ratio_tracks_a_real_difference():
    recs = _records("a", [True] * 10, cost=4.0) + _records("b", [True] * 10, cost=1.0)
    tasks = sorted({r["task_id"] for r in recs})
    point, lo, hi = bootstrap_cost_ratio(recs, "a", "b", tasks, resamples=500)
    assert point == pytest.approx(4.0)
    assert lo <= 4.0 <= hi
