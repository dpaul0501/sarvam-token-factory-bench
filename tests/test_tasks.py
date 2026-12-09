"""Task-set integrity. Guards the defects found in the 2026-12-09 audit."""
import pytest

from sarvambench.scoring import score
from sarvambench.tasks import build_tasks, make_long_doc

TASKS = build_tasks()
LONG = [t for t in TASKS if t["category"] == "long"]


def test_thirty_tasks_unique_ids():
    assert len(TASKS) == 30
    assert len({t["id"] for t in TASKS}) == 30


def test_every_task_has_a_check_and_budget():
    for t in TASKS:
        assert t["check"]["type"] in {"json_subset", "regex", "exact_token"}
        assert t["max_tokens"] >= 64
        assert t["system"] and t["user"]


@pytest.mark.parametrize("task", LONG, ids=[t["id"] for t in LONG])
def test_long_answer_occurs_exactly_once(task):
    """Audit defect 1. The original asserted 'at least once', which let
    answers like "6" (99 occurrences) through and made the check unsound."""
    answer = task["check"]["values"][0]
    assert task["user"].count(answer) == 1, (
        f"{task['id']}: answer {answer!r} occurs "
        f"{task['user'].count(answer)} times")


@pytest.mark.parametrize("task", LONG, ids=[t["id"] for t in LONG])
def test_long_answer_rejects_a_different_value(task):
    """A confident wrong answer must fail, even in the same shape."""
    answer = str(task["check"]["values"][0])
    if any(c.isdigit() for c in answer):
        wrong = "".join("9" if c.isdigit() else c for c in answer)
    else:
        wrong = answer[:-1] + "Z"          # e.g. RETRY-SIX -> RETRY-SIZ
    assert wrong != answer
    assert score(task, wrong) is False


@pytest.mark.parametrize("task", LONG, ids=[t["id"] for t in LONG])
def test_long_answer_rejects_an_essay_that_buries_it(task):
    """The response must be an answer, not prose that happens to contain it.

    This is the guard that makes `exact_token` safe for short answers: without
    a length bound, a model that refuses and then rambles can still match.
    """
    answer = str(task["check"]["values"][0])
    essay = (f"That is a good question about the handbook. The value {answer} "
             "appears somewhere in the text, but I am not confident this is "
             "the figure you want, because the document covers settlement, "
             "chargebacks, dormancy, KYC re-verification and several other "
             "policies that each carry their own thresholds and codes, so "
             "please verify against the authoritative internal source before "
             "relying on anything stated here in this particular answer.")
    assert len(essay) > task["check"]["max_chars"]
    assert score(task, essay) is False


@pytest.mark.parametrize("task", LONG, ids=[t["id"] for t in LONG])
def test_long_answer_accepts_a_short_natural_reply(task):
    answer = str(task["check"]["values"][0])
    assert score(task, f"The answer is {answer}.") is True


@pytest.mark.parametrize("task", LONG, ids=[t["id"] for t in LONG])
def test_long_docs_are_about_10k_tokens(task):
    approx = len(task["user"]) / 4
    assert 9000 < approx < 12000, approx


def test_long_docs_are_deterministic():
    a = make_long_doc(seed=42, fact_sentence="FACT-ONE.")
    b = make_long_doc(seed=42, fact_sentence="FACT-ONE.")
    assert a == b


def test_long_docs_differ_by_seed():
    a = make_long_doc(seed=1, fact_sentence="FACT-ONE.")
    b = make_long_doc(seed=2, fact_sentence="FACT-ONE.")
    assert a != b


def test_filler_carries_no_line_numbers():
    """Numbered filler is what scattered digits through the documents."""
    doc = make_long_doc(seed=7, fact_sentence="FACT-ONE.", target_chars=4000)
    for line in doc.splitlines():
        assert not line[:4].strip().rstrip(".").isdigit() or not line[:4].strip()


def test_code_checks_are_not_satisfied_by_echoing_the_prompt():
    """Audit defect 8."""
    for t in TASKS:
        if t["category"] == "code":
            assert score(t, t["user"]) is False, t["id"]
