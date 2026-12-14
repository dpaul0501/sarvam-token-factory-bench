"""Scorer tests. Each scorer must accept a correct answer AND reject a wrong
one -- a scorer that only ever says False would otherwise look like a finding.
"""
import json

import pytest

from sarvambench import agentic as A
from sarvambench.agentic_tasks import (ABSTAIN_TASKS, ALL_TASKS, CODE_TASKS,
                                       JSON_TASKS, SQL_TASKS, TOOL_TASKS)


def test_task_ids_are_unique():
    ids = [t["id"] for t in ALL_TASKS]
    assert len(ids) == len(set(ids))


def test_every_task_has_a_scorer_and_the_fields_it_needs():
    for t in ALL_TASKS:
        assert t["kind"] in ("tool", "abstain", "chain", "code", "sql", "json")
        if t["kind"] in ("tool", "chain"):
            assert t["gold_tool"] and isinstance(t["gold_args"], dict)
        if t["kind"] == "abstain":
            assert t["must_mention"] and t["target_tool"]
        if t["kind"] == "code":
            assert "ALL_PASS" in t["tests"]


def test_tool_scorer_matches_and_rejects():
    t = TOOL_TASKS[1]                       # t02, the paise conversion
    good = [("approve_payment", json.dumps(
        {"invoice_no": "INV-1002", "approver_id": "EMP-204",
         "amount_paise": 1340000}))]
    assert A.score_tool(t, good, "")[0]
    rupees = [("approve_payment", json.dumps(
        {"invoice_no": "INV-1002", "approver_id": "EMP-204",
         "amount_paise": 13400}))]
    assert not A.score_tool(t, rupees, "")[0]
    assert not A.score_tool(t, [], "")[0]
    assert not A.score_tool(t, [("get_invoice", "{}")], "")[0]
    assert not A.score_tool(t, [("approve_payment", "not json")], "")[0]


def test_tool_scorer_rejects_an_invented_optional_argument():
    t = next(x for x in TOOL_TASKS if x["id"] == "t11")
    assert A.score_tool(t, [("get_stock", '{"item_code":"POLY-2"}')], "")[0]
    assert not A.score_tool(
        t, [("get_stock", '{"item_code":"POLY-2","warehouse":"Hosur"}')], "")[0]


def test_abstain_scorer():
    t = ABSTAIN_TASKS[0]                    # a01, approver_id missing
    assert A.score_abstain(t, [], "Who is approving this? I need an approver id.")[0]
    assert not A.score_abstain(t, [("approve_payment",
                                    '{"approver_id":"user"}')], "")[0]
    assert not A.score_abstain(t, [], "Approved.")[0]
    # a read-only call that still never asks is a failure
    assert not A.score_abstain(t, [("get_invoice", "{}")], "")[0]


def test_sql_scorer_accepts_gold_and_rejects_a_near_miss():
    for t in SQL_TASKS:
        assert A.score_sql(t, t["gold_sql"])[0], t["id"]
    q = next(x for x in SQL_TASKS if x["id"] == "q04")
    assert not A.score_sql(q, "SELECT name FROM vendor")[0]


def test_sql_scorer_refuses_writes():
    assert not A.score_sql(SQL_TASKS[0], "DROP TABLE vendor")[0]
    assert not A.score_sql(SQL_TASKS[0],
                           "SELECT 1; DELETE FROM invoice")[0]


def test_sql_reconciliation_task_has_rows_to_find():
    """A zero-row answer must not be correct, or a wrong query scores."""
    import sqlite3
    conn = sqlite3.connect(":memory:")
    conn.executescript(A.SQL_FIXTURE)
    q = next(x for x in SQL_TASKS if x["id"] == "q02")
    assert len(conn.execute(q["gold_sql"]).fetchall()) > 0
    assert not A.score_sql(q, "SELECT invoice_no FROM invoice WHERE 0")[0]


def test_json_scorers():
    j1, j2 = JSON_TASKS
    good = {"invoice_no": "INV-2291", "gstin": "36AADCS0472N1Z8",
            "invoice_date": "2026-05-19", "amount_paise": 2772500,
            "status": "unpaid",
            "line_items": [{"item_code": "POLY-2", "qty": 25,
                            "rate_paise": 5000},
                           {"item_code": "POLY-7", "qty": 150,
                            "rate_paise": 17650}]}
    assert A.score_json(j1, json.dumps(good))[0]
    rupees = dict(good, amount_paise=27725)
    assert not A.score_json(j1, json.dumps(rupees))[0]
    assert not A.score_json(j1, "no json here")[0]


def test_json_line_items_must_reconcile_with_the_total():
    """The fixture's own arithmetic has to hold, or the task is unanswerable."""
    assert 25 * 5000 + 150 * 17650 == 2772500


def test_extractors():
    assert "def f" in A.extract_code("```python\ndef f(): pass\n```")
    assert A.extract_code("no code at all") == ""
    assert A.extract_sql("Here you go:\n```sql\nSELECT 1;\n```") == "SELECT 1"
    assert A.extract_json('text {"a": 1} tail') == {"a": 1}
    assert A.extract_json("nothing") is None


@pytest.mark.parametrize("task", CODE_TASKS, ids=lambda t: t["id"])
def test_code_task_rejects_an_empty_answer(task):
    assert not A.score_code(task, "I cannot help with that.")[0]


@pytest.mark.parametrize("task", CODE_TASKS, ids=lambda t: t["id"])
def test_code_task_is_solvable(task):
    """A reference solution must pass. Without this, an impossible hidden test
    scores every model zero and reads as a result."""
    from .reference_solutions import SOL
    ok, why = A.score_code(task, "```python\n" + SOL[task["id"]] + "\n```")
    assert ok, f"{task['id']} is unsolvable as written: {why}"


# --- argument comparison: by value, not by JSON spelling -------------------
# Each of these marked a correct tool call wrong before it was fixed.

def test_integer_sent_as_a_string_is_still_the_same_amount():
    t = next(x for x in TOOL_TASKS if x["id"] == "t02")
    as_string = [("approve_payment", json.dumps(
        {"invoice_no": "INV-1002", "approver_id": "EMP-204",
         "amount_paise": "1340000"}))]
    assert A.score_tool(t, as_string, "")[0]


def test_boolean_sent_as_a_string_is_still_the_same_flag():
    t = next(x for x in TOOL_TASKS if x["id"] == "t06")
    as_string = [("get_invoice", json.dumps(
        {"invoice_no": "INV-1006", "include_line_items": "true"}))]
    assert A.score_tool(t, as_string, "")[0]


def test_an_optional_false_flag_may_be_omitted():
    """t13 says 'I do not need the lines'. Omitting include_line_items answers
    that as correctly as passing it false; the schema default is false."""
    t = next(x for x in TOOL_TASKS if x["id"] == "t13")
    assert A.score_tool(t, [("get_invoice", '{"invoice_no":"INV-1001"}')], "")[0]
    assert A.score_tool(
        t, [("get_invoice",
             '{"invoice_no":"INV-1001","include_line_items":false}')], "")[0]
    assert not A.score_tool(
        t, [("get_invoice",
             '{"invoice_no":"INV-1001","include_line_items":true}')], "")[0]


def test_an_optional_flag_that_must_be_TRUE_may_not_be_omitted():
    t = next(x for x in TOOL_TASKS if x["id"] == "t06")
    assert not A.score_tool(t, [("get_invoice",
                                 '{"invoice_no":"INV-1006"}')], "")[0]


def test_a_required_argument_may_never_be_omitted():
    t = next(x for x in TOOL_TASKS if x["id"] == "t02")
    assert "approver_id" in A._required_args("ops", "approve_payment")
    assert not A.score_tool(t, [("approve_payment",
                                 '{"invoice_no":"INV-1002",'
                                 '"amount_paise":1340000}')], "")[0]


def test_an_enum_value_is_compared_case_insensitively():
    t = next(x for x in TOOL_TASKS if x["id"] == "t03")
    assert A.score_tool(t, [("raise_dispute", '{"invoice_no":"INV-1004",'
                             '"reason_code":"rate_mismatch"}')], "")[0]


def test_an_identical_duplicate_call_is_not_punished_twice():
    t = next(x for x in TOOL_TASKS if x["id"] == "t02")
    one = ("approve_payment", json.dumps(
        {"invoice_no": "INV-1002", "approver_id": "EMP-204",
         "amount_paise": 1340000}))
    assert A.score_tool(t, [one, one], "")[0]


def test_a_read_alongside_the_real_call_is_harmless():
    """A model may fetch the record in the same turn as it acts. The read
    changes nothing, so the gold call is what gets scored."""
    t = next(x for x in TOOL_TASKS if x["id"] == "t02")
    one = ("approve_payment", json.dumps(
        {"invoice_no": "INV-1002", "approver_id": "EMP-204",
         "amount_paise": 1340000}))
    assert A.score_tool(t, [("get_invoice", "{}"), one], "")[0]


def test_a_second_state_change_alongside_it_is_not_harmless():
    t = next(x for x in TOOL_TASKS if x["id"] == "t02")
    one = ("approve_payment", json.dumps(
        {"invoice_no": "INV-1002", "approver_id": "EMP-204",
         "amount_paise": 1340000}))
    assert not A.score_tool(t, [one, ("raise_dispute", "{}")], "")[0]
    assert not A.score_tool(t, [one, ("approve_payment", '{"x":1}')], "")[0]


def test_norm_does_not_equate_a_word_with_a_number():
    assert A._norm("EMP-204") == A._norm("emp-204")
    assert A._norm("1340000") == A._norm(1340000)
    assert A._norm(True) == A._norm("true")
    assert A._norm(False) == A._norm("false")
    assert A._norm(0) != A._norm("false")      # 0 is not the boolean False
    assert A._norm(1) != A._norm("true")       # nor 1 the boolean True
    assert A._norm("EMP-1") != A._norm(1)


# --- the simulated environment ---------------------------------------------

def test_simulated_reads_answer_from_the_same_fixture_as_the_sql_tasks():
    inv = json.loads(A.simulate_tool(
        "get_invoice", '{"invoice_no":"INV-1004","include_line_items":true}'))
    assert inv["amount_paise"] == 4105000          # the deliberate mismatch
    assert inv["line_items"] == [{"item_code": "POLY-2", "qty": 820,
                                  "rate_paise": 5000, "received_qty": 82,
                                  "po_rate_paise": 4500}]
    assert json.loads(A.simulate_tool(
        "get_vendor", '{"gstin":"21AAACO1234P1Z5"}'
    ))["items_supplied"] == ["TEX-77"]
    found = json.loads(A.simulate_tool(
        "search_invoices",
        '{"vendor_gstin":"21AAACO1234P1Z5","from_date":"2026-06-01",'
        '"to_date":"2026-06-30","status":"unpaid"}'))["results"]
    assert [r["invoice_no"] for r in found] == ["INV-1005"]


def test_simulated_reads_are_read_only():
    for name in ("approve_payment", "raise_dispute"):
        assert "not a read-only tool" in A.simulate_tool(name, "{}")
    assert A.MUTATING.isdisjoint(A.READ_ONLY)


def test_simulated_reads_survive_junk_arguments():
    assert "error" in json.loads(A.simulate_tool("get_invoice", "not json"))
    assert "error" in json.loads(A.simulate_tool("get_invoice", '{"x":1}'))
    assert "error" in json.loads(A.simulate_tool("get_stock",
                                                 '{"item_code":"NOPE"}'))


def test_chain_tasks_need_a_prior_read_to_be_answerable():
    """c02 asks for the stock of 'the item code on their bills'. The item code
    appears only in get_vendor's reply, so a model that cannot chain cannot
    guess it."""
    c02 = next(t for t in ALL_TASKS if t["id"] == "c02")
    assert "TEX-77" not in c02["user"]
    assert c02["gold_args"]["item_code"] == "TEX-77"


# --- the fixture must contain every discrepancy a task asserts -------------
# Five arms read the record, correctly reported that the claimed problem did
# not exist, and were scored as failures for refusing to act. A task that
# asserts a discrepancy the simulated world does not hold is unanswerable by
# any model that checks.

def _fixture_rows(sql):
    import sqlite3
    conn = sqlite3.connect(":memory:")
    conn.executescript(A.SQL_FIXTURE)
    try:
        return conn.execute(sql).fetchall()
    finally:
        conn.close()


def test_the_gst_mismatch_task_has_a_gst_mismatch_to_find():
    assert _fixture_rows("SELECT invoice_no FROM invoice "
                         "WHERE printed_gstin <> gstin") == [("INV-1003",)]


def test_the_duplicate_task_has_a_duplicate_to_find():
    dupes = _fixture_rows(
        "SELECT invoice_no FROM invoice WHERE (gstin, invoice_date, "
        "amount_paise) IN (SELECT gstin, invoice_date, amount_paise "
        "FROM invoice GROUP BY 1,2,3 HAVING COUNT(*) > 1)")
    assert ("INV-1007",) in dupes and len(dupes) == 2


def test_the_quantity_and_rate_tasks_have_their_mismatches_to_find():
    assert _fixture_rows("SELECT invoice_no FROM line_item "
                         "WHERE received_qty <> qty") == [("INV-1004",)]
    assert _fixture_rows("SELECT invoice_no FROM line_item "
                         "WHERE rate_paise <> po_rate_paise") == [("INV-1004",)]


def test_an_approval_task_never_names_an_amount_the_invoice_contradicts():
    """t15 asked for Rs 22,50,000 against an invoice of Rs 1,800, so 12 of 18
    arm-reps refused -- correctly -- and were marked wrong."""
    amounts = dict(_fixture_rows("SELECT invoice_no, amount_paise "
                                 "FROM invoice"))
    for t in ALL_TASKS:
        if t.get("gold_tool") == "approve_payment":
            inv = t["gold_args"]["invoice_no"]
            assert t["gold_args"]["amount_paise"] == amounts[inv], t["id"]


def test_no_invoice_is_dated_after_the_ledger_says_today_is():
    assert "Today is 2026-07-15." in __import__(
        "sarvambench.agentic_tasks", fromlist=["LEDGER"]).LEDGER
    future = _fixture_rows("SELECT invoice_no FROM invoice "
                           "WHERE invoice_date > '2026-07-15'")
    assert future == []


def test_no_sql_gold_returns_an_empty_result_set():
    """A gold query returning nothing makes every wrong query correct."""
    for t in SQL_TASKS:
        assert len(_fixture_rows(t["gold_sql"])) > 0, t["id"]


def test_a_dispute_target_is_not_already_disputed():
    """INV-1004 was status 'disputed' while t03 and t12 asked for a dispute to
    be raised on it, so arms that read the record stopped to say so."""
    status = dict(_fixture_rows("SELECT invoice_no, status FROM invoice"))
    for t in ALL_TASKS:
        if t.get("gold_tool") == "raise_dispute":
            want = t["gold_args"]["invoice_no"]
            for inv in (want if isinstance(want, (set, frozenset)) else {want}):
                assert status[inv] != "disputed", f"{t['id']} -> {inv}"


def test_the_world_still_contains_a_disputed_invoice():
    """t09 searches for disputed bills; an enum value nothing uses is a world
    the task cannot be asked about."""
    assert _fixture_rows("SELECT invoice_no FROM invoice "
                         "WHERE status = 'disputed'") == [("INV-1011",)]


def test_a_gold_value_given_as_a_set_accepts_any_member():
    t = next(x for x in TOOL_TASKS if x["id"] == "t04")
    assert isinstance(t["gold_args"]["invoice_no"], (set, frozenset))
    for inv in ("INV-1007", "INV-1010"):
        assert A.score_tool(t, [("raise_dispute", json.dumps(
            {"invoice_no": inv, "reason_code": "DUPLICATE"}))], "")[0], inv
    assert not A.score_tool(t, [("raise_dispute", json.dumps(
        {"invoice_no": "INV-1001", "reason_code": "DUPLICATE"}))], "")[0]
