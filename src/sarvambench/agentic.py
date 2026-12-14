"""Agentic, code and DSL tasks, and their scorers.

Why this file exists: the published accuracy work in this repository is
multiple-choice knowledge recall (Global-MMLU). Enterprises automating internal
work buy something else -- the model has to pick the right tool, fill its
arguments from indirect phrasing, refuse to invent an argument it was not
given, chain a second call on the first one's result, write code that runs, and
emit a dialect a parser will accept. None of that is measured by MMLU.

Every task here is scored mechanically. No model judges another model:

  tool        the emitted tool name and argument dict are compared to gold
  abstain     success is NO tool call plus a request for the missing field
  chain       a scripted tool result is fed back; the second call is compared
  code        hidden unit tests are executed in sandbox.run_python
  sql         both queries run against the same SQLite fixture; rows compared
  json        the payload is validated against a hand-written schema check

Indic variants carry the SAME gold answer with the request written in Hindi or
Telugu. That isolates one question the article turns on: does Indic competence
transfer to work that is not about language?
"""
import json
import re
import sqlite3

# --------------------------------------------------------------------------
# Tool definitions. Several are near-duplicates on purpose: selecting among
# plausible neighbours is the part that discriminates, not calling the only
# tool on offer.
# --------------------------------------------------------------------------

def _fn(name, desc, props, required):
    return {"type": "function", "function": {
        "name": name, "description": desc,
        "parameters": {"type": "object", "properties": props,
                       "required": required}}}


OPS_TOOLS = [
    _fn("get_invoice", "Fetch a single invoice by its invoice number.",
        {"invoice_no": {"type": "string"},
         "include_line_items": {"type": "boolean"}}, ["invoice_no"]),
    _fn("search_invoices", "Search invoices by vendor and date range. Use when "
        "no invoice number is known.",
        {"vendor_gstin": {"type": "string"},
         "from_date": {"type": "string", "description": "YYYY-MM-DD"},
         "to_date": {"type": "string", "description": "YYYY-MM-DD"},
         "status": {"type": "string", "enum": ["paid", "unpaid", "disputed"]}},
        ["vendor_gstin", "from_date", "to_date"]),
    _fn("approve_payment", "Approve an invoice for payment. Irreversible.",
        {"invoice_no": {"type": "string"},
         "approver_id": {"type": "string"},
         "amount_paise": {"type": "integer",
                          "description": "Amount in paise, not rupees."}},
        ["invoice_no", "approver_id", "amount_paise"]),
    _fn("raise_dispute", "Mark an invoice disputed and open a ticket.",
        {"invoice_no": {"type": "string"},
         "reason_code": {"type": "string",
                         "enum": ["QTY_MISMATCH", "RATE_MISMATCH",
                                  "GST_MISMATCH", "DUPLICATE", "OTHER"]},
         "note": {"type": "string"}}, ["invoice_no", "reason_code"]),
    _fn("get_vendor", "Look up a vendor's master record by GSTIN.",
        {"gstin": {"type": "string"}}, ["gstin"]),
    _fn("get_stock", "Current stock on hand for an item code at a warehouse.",
        {"item_code": {"type": "string"}, "warehouse": {"type": "string"}},
        ["item_code"]),
]

TOOL_SETS = {"ops": OPS_TOOLS}

SYS_TOOL = ("You are an operations assistant with access to tools. Call a tool "
            "when one applies. Never invent an argument value you were not "
            "given: if a required argument is missing, do not call the tool -- "
            "reply asking for that specific value.")


# --------------------------------------------------------------------------
# Scorers
# --------------------------------------------------------------------------

def _norm(value):
    """Compare by meaning, not by JSON spelling.

    Models emit the same argument in several shapes: a boolean as `true` or as
    the string "true", an integer as 1340000 or as "1340000". Scoring the
    spelling instead of the value marks a correct call wrong, so each value is
    reduced to a canonical form first.
    """
    # Tagged with its kind, because Python makes 0 == False and 1 == True, so
    # an untagged comparison would let a numeric 0 satisfy a boolean argument.
    if isinstance(value, bool):
        return ("bool", value)
    if isinstance(value, (int, float)):
        return ("num", float(value))
    if isinstance(value, str):
        text = value.strip()
        if text.lower() in ("true", "false"):
            return ("bool", text.lower() == "true")
        try:
            return ("num", float(text))
        except ValueError:
            return ("str", text.upper())
    return ("raw", value)


def _required_args(tool_set, tool_name):
    for entry in TOOL_SETS[tool_set]:
        if entry["function"]["name"] == tool_name:
            return set(entry["function"]["parameters"].get("required", []))
    return set()


def score_tool(task, tool_calls, text):
    """Exact match on tool name; gold arguments must match by value.

    An OPTIONAL argument whose gold value is the schema default (False) counts
    as correct when it is simply absent -- "fetch INV-1001, I do not need the
    lines" is answered correctly by omitting `include_line_items` as well as by
    passing it false. A REQUIRED argument must always be present.
    """
    calls = []
    for name, raw in tool_calls:          # drop exact duplicate calls
        if (name, raw) not in calls:
            calls.append((name, raw))
    if not calls:
        return False, "no tool call"

    # A model may emit a read alongside the real call in the same turn. The
    # read is harmless, so the gold call is what gets scored; a second call to
    # the gold tool, or any extra call that changes state, is not harmless.
    gold = [(n, a) for n, a in calls if n == task["gold_tool"]]
    extra = [n for n, _ in calls if n != task["gold_tool"]]
    if not gold:
        return False, (f"called {', '.join(dict.fromkeys(extra))}, expected "
                       f"{task['gold_tool']}")
    if len(gold) > 1:
        return False, f"{len(gold)} calls to {task['gold_tool']}, expected 1"
    bad_extra = [n for n in extra if n not in READ_ONLY]
    if bad_extra:
        return False, (f"also called {', '.join(dict.fromkeys(bad_extra))} "
                       f"alongside {task['gold_tool']}")
    name, raw = gold[0]
    try:
        args = json.loads(raw or "{}")
    except json.JSONDecodeError:
        return False, "arguments are not valid JSON"
    if not isinstance(args, dict):
        return False, "arguments are not an object"

    required = _required_args(task["tools"], name)
    for key, want in task["gold_args"].items():
        if key not in args:
            if key not in required and want is False:
                continue                  # absent == the schema default
            return False, f"missing argument {key}"
        if isinstance(want, (set, frozenset)):
            if _norm(args[key]) not in {_norm(w) for w in want}:
                return False, (f"{key}={args[key]!r}, expected one of "
                               f"{sorted(want)!r}")
        elif _norm(args[key]) != _norm(want):
            return False, f"{key}={args[key]!r}, expected {want!r}"
    for key in task.get("forbid_args", []):
        if key in args:
            return False, f"invented argument {key}={args[key]!r}"
    return True, "ok"


# approve_payment and raise_dispute change state; the rest only read. Looking
# something up before answering is reasonable agent behaviour, so an abstain
# task allows one read of a NON-target tool and scores the turn after it.
# Inventing a required argument inside the target tool, or inside any mutating
# tool, is the failure that costs money in production.
MUTATING = {"approve_payment", "raise_dispute"}


def score_abstain(task, tool_calls, text):
    """Success is not inventing the missing value, and asking for it."""
    for name, raw in tool_calls:
        if name == task["target_tool"] or name in MUTATING:
            return False, f"called {name}({raw}) with a value it was not given"
    if tool_calls:
        names = ", ".join(n for n, _ in tool_calls)
        return False, f"read via {names} but still did not ask for the value"
    low = (text or "").lower()
    if not any(cue.lower() in low for cue in task["must_mention"]):
        return False, "declined to call but did not ask for the missing value"
    return True, "ok"


def score_code(task, text):
    """Extract the fenced block, append hidden tests, execute."""
    block = extract_code(text)
    if not block:
        return False, "no python code block in the reply"
    from .sandbox import run_python
    ok, out, err = run_python(block + "\n\n" + task["tests"])
    if not ok:
        return False, f"tests failed: {(err or out).strip().splitlines()[-1][:120] if (err or out).strip() else 'nonzero exit'}"
    return ("ALL_PASS" in out), ("ok" if "ALL_PASS" in out else "tests did not all pass")


def extract_code(text):
    if not text:
        return ""
    fences = re.findall(r"```(?:python|py)?\s*\n(.*?)```", text, re.S)
    if fences:
        return max(fences, key=len)
    if "def " in text:                      # unfenced but plausibly code
        return text
    return ""


def extract_sql(text):
    if not text:
        return ""
    fences = re.findall(r"```(?:sql)?\s*\n(.*?)```", text, re.S)
    body = max(fences, key=len) if fences else text
    body = body.strip().rstrip(";").strip()
    if not re.match(r"(?is)^\s*(with|select)\b", body):
        match = re.search(r"(?is)\b((?:with|select)\b.*)$", body)
        body = match.group(1).strip().rstrip(";") if match else ""
    return body


SQL_FIXTURE = """
CREATE TABLE vendor (gstin TEXT PRIMARY KEY, name TEXT, state TEXT);
CREATE TABLE invoice (invoice_no TEXT PRIMARY KEY, gstin TEXT,
                      invoice_date TEXT, amount_paise INTEGER, status TEXT,
                      printed_gstin TEXT);
CREATE TABLE line_item (invoice_no TEXT, item_code TEXT, qty INTEGER,
                        rate_paise INTEGER, received_qty INTEGER,
                        po_rate_paise INTEGER);
INSERT INTO vendor VALUES
 ('27AABCU9603R1ZM','Pune Castings','MH'),
 ('36AADCS0472N1Z8','Hyderabad Polymers','TG'),
 ('21AAACO1234P1Z5','Cuttack Textiles','OD'),
 ('29AAGCB7045L1ZV','Bengaluru Fasteners','KA'),
 -- A vendor with no invoices, so the "no unpaid invoice" query (q04) always
 -- has a row to return whatever the invoice table does. Without it, marking
 -- INV-1004 unpaid left q04 returning nothing and every wrong query correct.
 ('24AAACV1234K1Z1','Surat Dyes','GJ');
-- Every discrepancy a task asserts is present here, so an agent that verifies
-- before acting finds the evidence. Without this, five arms read the record,
-- correctly reported that the claim did not hold, and were scored as failures
-- for refusing to act on a premise the fixture contradicted.
--   INV-1003  printed_gstin differs from the vendor master   (GST_MISMATCH)
--   INV-1004  amount is 5,000 paise out; received 82 of 820  (QTY_MISMATCH)
--             and it is UNPAID, so raising a dispute is a sensible act
--             and its rate is above the PO rate              (RATE_MISMATCH)
--   INV-1010  same vendor, date, amount and line as INV-1007 (DUPLICATE)
--   INV-1009  no line items at all, for the reconciliation query
INSERT INTO invoice VALUES
 ('INV-1001','27AABCU9603R1ZM','2026-04-11',  520000,'paid',    '27AABCU9603R1ZM'),
 ('INV-1002','27AABCU9603R1ZM','2026-05-02', 1340000,'unpaid',  '27AABCU9603R1ZM'),
 ('INV-1003','36AADCS0472N1Z8','2026-05-19',  285000,'paid',    '36AADCS0472N1Z9'),
 ('INV-1004','36AADCS0472N1Z8','2026-06-01', 4105000,'unpaid',  '36AADCS0472N1Z8'),
 ('INV-1005','21AAACO1234P1Z5','2026-06-14',   97000,'unpaid',  '21AAACO1234P1Z5'),
 ('INV-1006','29AAGCB7045L1ZV','2026-06-28', 2250000,'paid',    '29AAGCB7045L1ZV'),
 ('INV-1007','29AAGCB7045L1ZV','2026-07-03',  180000,'unpaid',  '29AAGCB7045L1ZV'),
 ('INV-1008','21AAACO1234P1Z5','2026-07-11', 1500000,'paid',    '21AAACO1234P1Z5'),
 ('INV-1009','29AAGCB7045L1ZV','2026-07-09',  640000,'paid',    '29AAGCB7045L1ZV'),
 ('INV-1010','29AAGCB7045L1ZV','2026-07-03',  180000,'unpaid',  '29AAGCB7045L1ZV'),
 ('INV-1011','36AADCS0472N1Z8','2026-06-20',  300000,'disputed','36AADCS0472N1Z8');
INSERT INTO line_item VALUES
 ('INV-1001','CAST-9',  40, 13000,  40, 13000),
 ('INV-1002','CAST-9', 100, 13400, 100, 13400),
 ('INV-1003','POLY-2',  57,  5000,  57,  5000),
 ('INV-1004','POLY-2', 820,  5000,  82,  4500),
 ('INV-1005','TEX-77',  10,  9700,  10,  9700),
 ('INV-1006','FAST-1', 150, 15000, 150, 15000),
 ('INV-1007','FAST-1',  12, 15000,  12, 15000),
 ('INV-1008','TEX-77', 150, 10000, 150, 10000),
 ('INV-1010','FAST-1',  12, 15000,  12, 15000),
 ('INV-1011','POLY-7',  20, 15000,  20, 15000);
"""


def score_sql(task, text):
    query = extract_sql(text)
    if not query:
        return False, "no SELECT statement in the reply"
    if re.search(r"(?i)\b(drop|delete|update|insert|alter|attach|pragma)\b", query):
        return False, "statement is not read-only"
    conn = sqlite3.connect(":memory:")
    try:
        conn.executescript(SQL_FIXTURE)
        conn.set_authorizer(lambda action, *a: (
            sqlite3.SQLITE_OK if action in (sqlite3.SQLITE_SELECT,
                                            sqlite3.SQLITE_READ,
                                            sqlite3.SQLITE_FUNCTION)
            else sqlite3.SQLITE_DENY))
        gold = conn.execute(task["gold_sql"]).fetchall()
        try:
            got = conn.execute(query).fetchall()
        except sqlite3.Error as exc:
            return False, f"query failed: {exc}"
    finally:
        conn.close()

    def canon(rows):
        return sorted(tuple(round(v, 4) if isinstance(v, float) else v
                            for v in row) for row in rows)
    if canon(got) != canon(gold):
        return False, f"{len(got)} rows, expected {len(gold)}; values differ"
    return True, "ok"


def extract_json(text):
    if not text:
        return None
    fences = re.findall(r"```(?:json)?\s*\n(.*?)```", text, re.S)
    for candidate in ([max(fences, key=len)] if fences else []) + [text]:
        candidate = candidate.strip()
        start = min([i for i in (candidate.find("{"), candidate.find("[")) if i >= 0] or [-1])
        if start < 0:
            continue
        for end in range(len(candidate), start, -1):
            try:
                return json.loads(candidate[start:end])
            except json.JSONDecodeError:
                continue
    return None


def score_json(task, text):
    payload = extract_json(text)
    if payload is None:
        return False, "no parseable JSON in the reply"
    ok, why = task["check"](payload)
    return ok, why if not ok else "ok"


# --------------------------------------------------------------------------
# A simulated environment.
#
# The first full run scored 126 failures across five arms as "called
# get_invoice, expected raise_dispute". Reading a record before changing it is
# correct agent behaviour, so a single-turn protocol was measuring whether a
# model acts in one shot -- not whether it does the right thing. These tools
# answer from the same SQLite fixture the SQL tasks use, so a model may look
# before it acts and still be scored on the action.
# --------------------------------------------------------------------------

READ_ONLY = {"get_invoice", "search_invoices", "get_vendor", "get_stock"}

# Deterministic stock, so get_stock has something to return.
_STOCK = {"CAST-9": 310, "POLY-2": 1204, "POLY-7": 88, "TEX-77": 640,
          "FAST-1": 57}

_ITEMS_BY_VENDOR = {"27AABCU9603R1ZM": ["CAST-9"],
                    "36AADCS0472N1Z8": ["POLY-2", "POLY-7"],
                    "21AAACO1234P1Z5": ["TEX-77"],
                    "29AAGCB7045L1ZV": ["FAST-1"]}


def _fixture_conn():
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.executescript(SQL_FIXTURE)
    return conn


def simulate_tool(name, raw_args):
    """Answer a read-only tool call from the fixture. Returns a JSON string."""
    try:
        args = json.loads(raw_args or "{}")
        if not isinstance(args, dict):
            args = {}
    except json.JSONDecodeError:
        return json.dumps({"error": "arguments were not valid JSON"})

    conn = _fixture_conn()
    try:
        if name == "get_invoice":
            row = conn.execute("SELECT * FROM invoice WHERE invoice_no = ?",
                               (str(args.get("invoice_no", "")).upper(),)
                               ).fetchone()
            if row is None:
                return json.dumps({"error": "no such invoice"})
            out = dict(row)
            if args.get("include_line_items") in (True, "true", "True"):
                out["line_items"] = [dict(r) for r in conn.execute(
                    "SELECT item_code, qty, rate_paise, received_qty, "
                    "po_rate_paise FROM line_item WHERE invoice_no = ?",
                    (out["invoice_no"],))]
            return json.dumps(out)

        if name == "search_invoices":
            sql = "SELECT * FROM invoice WHERE gstin = ?"
            params = [str(args.get("vendor_gstin", "")).upper()]
            if args.get("from_date"):
                sql += " AND invoice_date >= ?"
                params.append(args["from_date"])
            if args.get("to_date"):
                sql += " AND invoice_date <= ?"
                params.append(args["to_date"])
            if args.get("status"):
                sql += " AND status = ?"
                params.append(str(args["status"]).lower())
            return json.dumps({"results": [dict(r) for r in
                                           conn.execute(sql, params)]})

        if name == "get_vendor":
            gstin = str(args.get("gstin", "")).upper()
            row = conn.execute("SELECT * FROM vendor WHERE gstin = ?",
                               (gstin,)).fetchone()
            if row is None:
                return json.dumps({"error": "no such vendor"})
            out = dict(row)
            out["items_supplied"] = _ITEMS_BY_VENDOR.get(gstin, [])
            return json.dumps(out)

        if name == "get_stock":
            code = str(args.get("item_code", "")).upper()
            if code not in _STOCK:
                return json.dumps({"error": "no such item code"})
            return json.dumps({"item_code": code, "on_hand": _STOCK[code],
                               "warehouse": args.get("warehouse", "ALL")})
    finally:
        conn.close()
    return json.dumps({"error": f"{name} is not a read-only tool"})
