"""Scorer unit tests. These must pass before any paid run."""
import pytest

from sarvambench.scoring import extract_json_object, score, values_equal
from sarvambench.tasks import build_tasks

TASKS = {t["id"]: t for t in build_tasks()}

CASES = [
    # (task_id, response, expected verdict)
    ("code-01", '{"name":"clamp","args":["x","lo","hi"],"returns":"float"}', True),
    ("code-01", '```json\n{"name":"clamp","returns":"float"}\n```', True),
    ("code-01", '{"name":"clamp","returns":{"type":"float"}}', False),
    ("code-01", '{"name":"clip","returns":"float"}', False),
    ("code-02", '{"result": 4}', True),
    ("code-02", '{"result": "4"}', True),
    ("code-02", '{"result": 11}', False),
    ("code-03", "s[::-1]", True),
    ("code-03", "s[:: -1]", True),
    ("code-03", "''.join(reversed(s))", False),
    ("code-04", '{"valid": false, "reason":"trailing comma"}', True),
    ("code-04", '{"valid": "false"}', True),
    ("code-04", '{"valid": true}', False),
    ("code-05", '{"structure":"set"}', True),
    ("code-05", '{"structure":"Set"}', True),
    ("code-05", '{"structure":"list"}', False),
    ("code-06", '{"status": 403}', True),
    ("code-06", '{"status": 401}', False),
    ("code-07", '{"aggregate":"COUNT","rows_scanned_table":"orders"}', True),
    ("code-07", "SELECT count(*) FROM orders WHERE status='paid'", False),  # echo must not pass
    ("code-08", '{"complexity":"O(log n)"}', True),
    ("code-08", '{"complexity":"O(n)"}', False),
    ("code-09", '{"count": 3}', True),
    ("code-09", '{"count": 4}', False),
    ("code-10", '{"bug":"ZeroDivisionError","line":2}', True),
    ("hindi-01", '{"category":"payment_failure","priority":"high","escalate":true}', True),
    ("hindi-01", '{"category":"payment_failure","priority":"high","escalate":false}', False),
    ("hindi-02", '{"category":"kyc","priority":"low","escalate":false}', True),
    ("hindi-03", 'Here you go: {"category":"fraud","priority":"high","escalate":true}', True),
    ("long-01", "XB-4471", True),
    ("long-01", "The code is XB-4471.", True),
    ("long-01", "XB-4417", False),
    ("long-03", "23:45", True),
    ("long-05", "2,00,000", True),
    # the defect that made 5 of 10 long checks unsound: prose that merely
    # contains the digits must NOT pass
    ("long-09", "RETRY-SIX", True),
    ("long-09", "I could not find a retry policy, but section 6 covers retries "
                "and the handbook mentions 6 business days elsewhere in the text "
                "which may or may not be relevant to this question at all.", False),
    ("long-02", "PAISE-37", True),
    ("long-10", "SLA-36WH", True),
    # degenerate
    ("code-01", "", False),
    ("code-01", "   ", False),
    ("code-01", "I cannot help with that.", False),
    ("long-01", "", False),
]


@pytest.mark.parametrize("task_id,response,expected", CASES)
def test_score(task_id, response, expected):
    assert score(TASKS[task_id], response) is expected


def test_extract_nested_json():
    assert extract_json_object('{"a":{"b":1}}') == {"a": {"b": 1}}


def test_extract_recovers_after_bad_object():
    assert extract_json_object('{bad} then {"ok":1}') == {"ok": 1}


def test_extract_returns_none_when_absent():
    assert extract_json_object("no json here") is None


def test_extract_ignores_stray_closing_brace():
    assert extract_json_object('} {"a":1}') == {"a": 1}


@pytest.mark.parametrize("got,want,expected", [
    (True, True, True), (False, True, False),
    ("true", True, True), ("no", False, True), ("maybe", True, False),
    ("4", 4, True), (4.0, 4, True), ("x", 4, False), (None, 4, False),
    ("Set", "set", True), (" set ", "set", True),
])
def test_values_equal(got, want, expected):
    assert values_equal(got, want) is expected


def test_unknown_check_type_raises():
    with pytest.raises(ValueError):
        score({"check": {"type": "vibes"}}, "anything")
