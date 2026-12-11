import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))

from sarvambench.pricing import (  # noqa: E402
    dispersion,
    implied_fx,
    median_implied_fx,
    ratio_to,
    reference_price,
)


def test_implied_fx_is_the_rate_that_makes_the_prices_equal():
    assert implied_fx(13.5, 0.15) == 90.0
    assert implied_fx(126.0, 1.40) == 90.0


def test_implied_fx_guards_division_by_zero_and_missing():
    assert implied_fx(13.5, 0) is None
    assert implied_fx(13.5, None) is None
    assert implied_fx(None, 0.15) is None


def test_reference_price_needs_agreement_not_just_a_plurality():
    # three of four agree -> there is a reference price
    quotes = [{"input": 0.15}, {"input": 0.15}, {"input": 0.15}, {"input": 0.563}]
    assert reference_price(quotes, "input") == 0.15


def test_split_market_has_no_reference_price():
    # two and two: reporting either as "the" market price would be a lie
    quotes = [{"input": 0.15}, {"input": 0.15}, {"input": 0.30}, {"input": 0.40}]
    assert reference_price(quotes, "input") is None


def test_reference_price_ignores_missing_fields():
    quotes = [{"input": 1.4}, {"input": None}, {"input": 1.4}]
    assert reference_price(quotes, "input") == 1.4


def test_reference_price_of_nothing_is_none():
    assert reference_price([], "input") is None
    assert reference_price([{"input": None}], "input") is None


def test_dispersion_of_identical_rates_is_one():
    assert dispersion([90.0, 90.0, 90.0]) == 1.0


def test_dispersion_needs_two_values():
    assert dispersion([90.0]) is None
    assert dispersion([]) is None


def test_dispersion_reports_the_spread():
    assert abs(dispersion([83.33, 90.0]) - 1.08) < 0.01


def test_ratio_to_detects_parity_and_premium():
    # Sarvam GLM 5.3 Flash input vs the 0.15 reference, at the implied rate
    assert abs(ratio_to(13.5, 0.15, 90.0) - 1.0) < 1e-9
    # vs DeepInfra's discounted GLM 5.3 input
    assert abs(ratio_to(126.0, 0.563, 90.0) - 2.486) < 0.01


def test_ratio_to_guards_bad_inputs():
    assert ratio_to(13.5, 0, 90.0) is None
    assert ratio_to(13.5, 0.15, None) is None
    assert ratio_to(13.5, None, 90.0) is None


def test_median_implied_fx_resists_one_outlier():
    # a single odd cached-input rate must not drag the estimate
    pairs = [(13.5, 0.15), (45.0, 0.5), (126.0, 1.4), (2.5, 0.03)]
    assert median_implied_fx(pairs) == 90.0


def test_median_implied_fx_of_nothing_is_none():
    assert median_implied_fx([]) is None
