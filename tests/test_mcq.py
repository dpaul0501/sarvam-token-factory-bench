"""Answer extraction. Every accuracy number depends on this function."""
import pytest
from sarvambench.mcq import extract_choice, is_correct


def test_labelled_answer():
    assert extract_choice("Answer: B") == "B"
    assert extract_choice("answer - (c)") == "C"
    assert extract_choice("**Answer:** D") == "D"
    assert extract_choice("The answer is A") == "A"


def test_takes_last_label_because_reasoning_restates_options():
    # a reasoning model enumerates, then concludes; the conclusion must win
    text = ("Option A looks plausible. Answer: A would be wrong though.\n"
            "On reflection, Answer: C")
    assert extract_choice(text) == "C"


def test_bare_letter_fallback():
    assert extract_choice("C") == "C"
    assert extract_choice("I think it is D.") == "D"


def test_letters_inside_words_are_not_answers():
    # 'A' in "Avogadro" or a stray 'b' in "bonding" must not be picked up
    assert extract_choice("Avogadro constant and bonding") is None
    assert extract_choice("DNA") is None


def test_no_commitment_scores_wrong_not_dropped():
    for t in ["", None, "I cannot determine this.", "???"]:
        assert extract_choice(t) is None
        assert is_correct(t, "A") is False


def test_case_insensitive():
    assert extract_choice("answer: b") == "B"


def test_option_echo_then_answer():
    text = ("A. 0\nB. 4\nC. 2\nD. 6\n\nAnswer: B")
    assert extract_choice(text) == "B"


def test_is_correct_matches_only_gold():
    assert is_correct("Answer: B", "B") is True
    assert is_correct("Answer: B", "C") is False


def test_is_correct_rejects_bad_gold():
    with pytest.raises(ValueError):
        is_correct("Answer: B", "E")
    with pytest.raises(ValueError):
        is_correct("Answer: B", None)
