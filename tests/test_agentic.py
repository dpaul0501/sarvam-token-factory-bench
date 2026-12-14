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
            assert t["must_mention"] and t["target_tool"] and t["read_result"]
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
