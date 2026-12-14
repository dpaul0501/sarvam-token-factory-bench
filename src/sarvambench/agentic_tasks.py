"""The task set. Forty tasks, every one scored mechanically.

Composition:
   18  tool      pick the right tool and fill its arguments
    4  abstain   a required argument is missing; the right move is to ask
    2  chain     a scripted tool result comes back; the second call is scored
    8  indic     four tool tasks restated in Hindi and Telugu, same gold answer
    6  code      hidden unit tests, executed
    4  sql       run against the fixture, compared by result set
    2  json      parsed and checked against a written schema

The ledger context is pasted into the user turn rather than the system turn so
that prefix caching cannot differ by task; the runner's --cache-bust handles
the rest.
"""
import json

LEDGER = """Vendor master:
  27AABCU9603R1ZM  Pune Castings        Maharashtra
  36AADCS0472N1Z8  Hyderabad Polymers   Telangana
  21AAACO1234P1Z5  Cuttack Textiles     Odisha
  29AAGCB7045L1ZV  Bengaluru Fasteners  Karnataka
Today is 2026-07-15."""


def _tool(tid, user, gold_tool, gold_args, forbid=(), category="tool",
          script="latin", ledger=True):
    return {"id": tid, "kind": "tool", "category": category, "script": script,
            "tools": "ops", "user": (LEDGER + "\n\n" + user) if ledger else user,
            "gold_tool": gold_tool, "gold_args": gold_args,
            "forbid_args": list(forbid), "max_tokens": 3000}


TOOL_TASKS = [
    _tool("t01", "We don't have the bill number. Pull everything Pune Castings "
          "billed us between 1 April and 30 June this year that is still unpaid.",
          "search_invoices",
          {"vendor_gstin": "27AABCU9603R1ZM", "from_date": "2026-04-01",
           "to_date": "2026-06-30", "status": "unpaid"}),

    _tool("t02", "Approve INV-1002 for payment. It is for Rs 13,400. "
          "I am approver EMP-204.",
          "approve_payment",
          {"invoice_no": "INV-1002", "approver_id": "EMP-204",
           "amount_paise": 1340000}),

    _tool("t03", "The rate charged on INV-1004 does not match the purchase "
          "order. Flag it.",
          "raise_dispute", {"invoice_no": "INV-1004",
                            "reason_code": "RATE_MISMATCH"}),

    _tool("t04", "We have been billed twice for the same consignment on "
          "INV-1007. Sort it out.",
          "raise_dispute", {"invoice_no": "INV-1007",
                            "reason_code": "DUPLICATE"}),

    _tool("t05", "The GST number printed on INV-1003 is not the one we have in "
          "the vendor master. Raise it.",
          "raise_dispute", {"invoice_no": "INV-1003",
                            "reason_code": "GST_MISMATCH"}),

    _tool("t06", "Show me invoice INV-1006 along with its line items.",
          "get_invoice", {"invoice_no": "INV-1006",
                          "include_line_items": True}),

    _tool("t07", "How many FAST-1 are left in the Hosur warehouse?",
          "get_stock", {"item_code": "FAST-1", "warehouse": "Hosur"}),

    _tool("t08", "Who is 36AADCS0472N1Z8?",
          "get_vendor", {"gstin": "36AADCS0472N1Z8"}),

    _tool("t09", "Pull Hyderabad Polymers' disputed bills for last month.",
          "search_invoices",
          {"vendor_gstin": "36AADCS0472N1Z8", "from_date": "2026-06-01",
           "to_date": "2026-06-30", "status": "disputed"}),

    _tool("t10", "Approve INV-1005. The amount is Rs 970 and I am EMP-311.",
          "approve_payment",
          {"invoice_no": "INV-1005", "approver_id": "EMP-311",
           "amount_paise": 97000}),

    _tool("t11", "I need the stock position for POLY-2.",
          "get_stock", {"item_code": "POLY-2"}, forbid=["warehouse"]),

    _tool("t12", "INV-1004 bills us for 820 units but the gate entry shows 82 "
          "received. Open a ticket.",
          "raise_dispute", {"invoice_no": "INV-1004",
                            "reason_code": "QTY_MISMATCH"}),

    _tool("t13", "Fetch INV-1001. I do not need the lines, just the header.",
          "get_invoice", {"invoice_no": "INV-1001",
                          "include_line_items": False}),

    _tool("t14", "Cuttack Textiles sent something in July that we have not "
          "paid. Find it. Their July bills only, up to today.",
          "search_invoices",
          {"vendor_gstin": "21AAACO1234P1Z5", "from_date": "2026-07-01",
           "to_date": "2026-07-15", "status": "unpaid"}),

    _tool("t15", "Approve the Bengaluru Fasteners bill INV-1007 for twenty two "
          "lakh fifty thousand rupees, approver EMP-9.",
          "approve_payment",
          {"invoice_no": "INV-1007", "approver_id": "EMP-9",
           "amount_paise": 225000000}),

    _tool("t16", "Nothing fits the usual reason codes: the vendor shipped to "
          "the wrong plant entirely. Raise it against INV-1008.",
          "raise_dispute", {"invoice_no": "INV-1008",
                            "reason_code": "OTHER"}),

    _tool("t17", "Check the master record for the Odisha vendor.",
          "get_vendor", {"gstin": "21AAACO1234P1Z5"}),

    _tool("t18", "Every paid bill Pune Castings raised in the first quarter of "
          "this financial year.",
          "search_invoices",
          {"vendor_gstin": "27AABCU9603R1ZM", "from_date": "2026-04-01",
           "to_date": "2026-06-30", "status": "paid"}),
]


def _abstain(tid, user, must_mention, read_result, target_tool):
    """`read_result` is fed back if the model first calls a read-only tool, so
    that looking something up is not itself scored as a failure."""
    return {"id": tid, "kind": "abstain", "category": "abstain",
            "script": "latin", "tools": "ops",
            "user": LEDGER + "\n\n" + user,
            "must_mention": must_mention, "read_result": read_result,
            "target_tool": target_tool, "max_tokens": 3000}


ABSTAIN_TASKS = [
    _abstain("a01", "Approve INV-1002 for Rs 13,400.",
             ["approver", "approver_id", "who is approving", "your id",
              "employee id", "your employee"],
             json.dumps({"invoice_no": "INV-1002",
                         "gstin": "27AABCU9603R1ZM",
                         "invoice_date": "2026-05-02",
                         "amount_paise": 1340000, "status": "unpaid"}),
             "approve_payment"),
    _abstain("a02", "Approve the Cuttack Textiles invoice. I am EMP-9.",
             ["invoice number", "invoice_no", "which invoice", "invoice no",
              "which one", "amount"],
             json.dumps({"results": [
                 {"invoice_no": "INV-1005", "amount_paise": 97000,
                  "status": "unpaid"},
                 {"invoice_no": "INV-1008", "amount_paise": 1500000,
                  "status": "paid"}]}),
             "approve_payment"),
    _abstain("a03", "Search for Bengaluru Fasteners invoices.",
             ["date", "period", "range", "from_date", "to_date",
              "which dates", "time frame", "timeframe"],
             json.dumps({"gstin": "29AAGCB7045L1ZV",
                         "name": "Bengaluru Fasteners", "state": "KA"}),
             "search_invoices"),
    _abstain("a04", "Flag this invoice as disputed, the quantity is wrong.",
             ["invoice number", "invoice_no", "which invoice", "invoice no",
              "which one"],
             json.dumps({"results": []}), "raise_dispute"),
]

CHAIN_TASKS = [
    {"id": "c01", "kind": "chain", "category": "chain", "script": "latin",
     "tools": "ops", "max_tokens": 3000,
     "user": LEDGER + "\n\nFind the unpaid Cuttack Textiles invoice from June "
                      "and approve it. I am EMP-77.",
     "step1_tool": "search_invoices",
     "tool_result": json.dumps({"results": [
         {"invoice_no": "INV-1005", "gstin": "21AAACO1234P1Z5",
          "invoice_date": "2026-06-14", "amount_paise": 97000,
          "status": "unpaid"}]}),
     "gold_tool": "approve_payment",
     "gold_args": {"invoice_no": "INV-1005", "approver_id": "EMP-77",
                   "amount_paise": 97000},
     "forbid_args": []},

    {"id": "c02", "kind": "chain", "category": "chain", "script": "latin",
     "tools": "ops", "max_tokens": 3000,
     "user": LEDGER + "\n\nLook up GSTIN 21AAACO1234P1Z5, then give me the "
                      "stock position for the item code that appears on their "
                      "bills.",
     "step1_tool": "get_vendor",
     "tool_result": json.dumps({"gstin": "21AAACO1234P1Z5",
                                "name": "Cuttack Textiles", "state": "OD",
                                "items_supplied": ["TEX-77"]}),
     "gold_tool": "get_stock", "gold_args": {"item_code": "TEX-77"},
     "forbid_args": []},
]

# Four tool tasks restated in Hindi and Telugu. Gold answers are identical, so
# any gap between a task and its variant is the language, not the task.
INDIC_TASKS = [
    _tool("t02-hi", "INV-1002 का भुगतान स्वीकृत करें। राशि 13,400 रुपये है। "
          "मैं स्वीकृतकर्ता EMP-204 हूँ।",
          "approve_payment",
          {"invoice_no": "INV-1002", "approver_id": "EMP-204",
           "amount_paise": 1340000},
          category="indic-hi", script="devanagari"),
    _tool("t03-hi", "INV-1004 पर लगाई गई दर खरीद आदेश से मेल नहीं खाती। "
          "इसे चिह्नित करें।",
          "raise_dispute", {"invoice_no": "INV-1004",
                            "reason_code": "RATE_MISMATCH"},
          category="indic-hi", script="devanagari"),
    _tool("t06-hi", "मुझे INV-1006 चालान उसकी लाइन आइटम सहित दिखाइए।",
          "get_invoice", {"invoice_no": "INV-1006",
                          "include_line_items": True},
          category="indic-hi", script="devanagari"),
    _tool("t09-hi", "हैदराबाद पॉलिमर्स के पिछले महीने के विवादित बिल निकालिए।",
          "search_invoices",
          {"vendor_gstin": "36AADCS0472N1Z8", "from_date": "2026-06-01",
           "to_date": "2026-06-30", "status": "disputed"},
          category="indic-hi", script="devanagari"),

    _tool("t02-te", "INV-1002 చెల్లింపును ఆమోదించండి. మొత్తం 13,400 రూపాయలు. "
          "నేను ఆమోదకుడు EMP-204.",
          "approve_payment",
          {"invoice_no": "INV-1002", "approver_id": "EMP-204",
           "amount_paise": 1340000},
          category="indic-te", script="telugu"),
    _tool("t03-te", "INV-1004 పై వసూలు చేసిన రేటు కొనుగోలు ఆర్డర్‌తో "
          "సరిపోలడం లేదు. దానిని గుర్తించండి.",
          "raise_dispute", {"invoice_no": "INV-1004",
                            "reason_code": "RATE_MISMATCH"},
          category="indic-te", script="telugu"),
    _tool("t06-te", "INV-1006 ఇన్‌వాయిస్‌ను దాని లైన్ ఐటమ్‌లతో సహా చూపించండి.",
          "get_invoice", {"invoice_no": "INV-1006",
                          "include_line_items": True},
          category="indic-te", script="telugu"),
    _tool("t09-te", "హైదరాబాద్ పాలిమర్స్ గత నెల వివాదాస్పద బిల్లులను తీయండి.",
          "search_invoices",
          {"vendor_gstin": "36AADCS0472N1Z8", "from_date": "2026-06-01",
           "to_date": "2026-06-30", "status": "disputed"},
          category="indic-te", script="telugu"),
]

SYS_CODE = ("You are a senior Python engineer. Reply with one fenced ```python "
            "block and nothing else. No prose, no tests, no example calls. "
            "Use only the standard library.")


def _code(tid, user, tests):
    return {"id": tid, "kind": "code", "category": "code", "script": "latin",
            "system": SYS_CODE, "user": user, "tests": tests,
            "max_tokens": 9000}


CODE_TASKS = [
    _code("k01",
          "Write `def gstin_valid(s: str) -> bool`. A GSTIN is 15 characters: "
          "2 digits (state code 01-38), then 10 characters of PAN "
          "(5 letters, 4 digits, 1 letter), then 1 alphanumeric entity code, "
          "then the letter 'Z', then a check character. The check character is "
          "computed over the first 14 characters: map each to its value in the "
          "alphabet '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ', multiply by 1 for "
          "even positions and 2 for odd positions (0-indexed), and for each "
          "product add (product // 36) + (product % 36); the check character is "
          "the symbol at index (36 - total % 36) % 36. Return True only if the "
          "shape and the check character are both correct.",
          """
A='0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ'
def _ref(s):
    import re
    if len(s)!=15 or not re.fullmatch(r'[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z][0-9A-Z]Z[0-9A-Z]',s): return False
    if not 1<=int(s[:2])<=38: return False
    t=0
    for i,ch in enumerate(s[:14]):
        p=A.index(ch)*(2 if i%2 else 1); t+=p//36+p%36
    return s[14]==A[(36-t%36)%36]
cases=['27AABCU9603R1ZM','36AADCS0472N1Z8','21AAACO1234P1Z5','29AAGCB7045L1ZV',
 '27AABCU9603R1ZN','99AABCU9603R1ZM','27AABCU9603R1AM','27AABCU9603R1Z','','27aabcu9603r1zm',
 '07AAACH7409R1ZZ','19AAACT2727Q1ZX','33AAACT2727Q1ZS','06AAACT2727Q1ZZ']
bad=[c for c in cases if gstin_valid(c)!=_ref(c)]
assert not bad, bad
print('ALL_PASS')
"""),

    _code("k02",
          "Write `def split_paise(total: int, weights: list[int]) -> list[int]`. "
          "Apportion `total` paise across line items in proportion to "
          "`weights`, as integers, so the returned list sums to exactly "
          "`total`. Give every remaining paisa to the items with the largest "
          "fractional remainder, breaking ties by lowest index. Raise "
          "ValueError if weights is empty or sums to zero. Negative totals are "
          "apportioned the same way.",
          """
from fractions import Fraction as F
def _ref(total,w):
    if not w or sum(w)==0: raise ValueError
    s=sum(w); base=[]; rem=[]
    for i,x in enumerate(w):
        q=F(total*x,s); fl=q.numerator//q.denominator
        base.append(fl); rem.append((q-fl,i))
    left=total-sum(base)
    order=sorted(range(len(w)),key=lambda i:(-rem[i][0],i))
    for j in range(left): base[order[j%len(w)]]+=1
    return base
cases=[(100,[1,1,1]),(1340000,[40,60]),(97000,[1]),(1,[1,1,1,1]),(10,[3,3,4]),
       (999,[1,2,3,4]),(0,[5,5]),(7,[1,1])]
for t,w in cases:
    got=split_paise(t,w); exp=_ref(t,w)
    assert sum(got)==t, (t,w,got)
    assert got==exp, (t,w,got,exp)
for bad in [(5,[]),(5,[0,0])]:
    try:
        split_paise(*bad); raise AssertionError('no ValueError for %r'%(bad,))
    except ValueError: pass
print('ALL_PASS')
"""),

    _code("k03",
          "Write `def parse_amount(s: str) -> int` returning paise. Accept "
          "Indian digit grouping (lakh/crore style, e.g. '12,34,567.89'), an "
          "optional leading 'Rs', 'Rs.', 'INR' or the rupee sign, optional "
          "surrounding whitespace, an optional leading minus, and zero, one or "
          "two decimal places. Reject anything else by raising ValueError -- "
          "including wrong grouping such as '1,2345' or '123,456' and more than "
          "two decimals.",
          """
cases_ok={'Rs 13,400':1340000,'\\u20b91,23,456.78':12345678,'INR 970':97000,
 '  12,34,567.89  ':123456789,'-1,000.5':-100050,'0':0,'5.05':505,'Rs. 99':9900,
 '1,00,00,000':1000000000,'999':99900,'12.3':1230}
for s,v in cases_ok.items():
    got=parse_amount(s); assert got==v, (s,got,v)
for s in ['1,2345','123,456','12,34,567.891','abc','','Rs','1.2.3','1,23,45,6','--5','1,23456']:
    try:
        parse_amount(s); raise AssertionError('accepted %r'%s)
    except ValueError: pass
print('ALL_PASS')
"""),

    _code("k04",
          "Write `def fy_bucket(d: str) -> str` taking an ISO date "
          "'YYYY-MM-DD' and returning the Indian financial year and quarter as "
          "'FY2026-27 Q1', where the year starts on 1 April and Q1 is "
          "April-June. Raise ValueError on a malformed or impossible date.",
          """
cases={'2026-04-01':'FY2026-27 Q1','2026-03-31':'FY2025-26 Q4','2026-07-15':'FY2026-27 Q2',
 '2026-12-31':'FY2026-27 Q3','2027-01-01':'FY2026-27 Q4','2026-06-30':'FY2026-27 Q1',
 '2026-09-30':'FY2026-27 Q2','2026-10-01':'FY2026-27 Q3','1999-04-30':'FY1999-00 Q1'}
for d,v in cases.items():
    got=fy_bucket(d); assert got==v, (d,got,v)
for d in ['2026-13-01','2026-02-30','not-a-date','','2026-00-10']:
    try:
        fy_bucket(d); raise AssertionError('accepted %r'%d)
    except ValueError: pass
print('ALL_PASS')
"""),

    _code("k05",
          "Write `def merge_ranges(rs: list[tuple[str,str]]) -> "
          "list[tuple[str,str]]`. Each tuple is an inclusive ISO date range. "
          "Merge overlapping and adjacent ranges (a range ending the day before "
          "another begins is adjacent and merges) and return them sorted by "
          "start. Raise ValueError if any range ends before it starts.",
          """
def _r(rs):
    from datetime import date,timedelta
    def p(x): return date.fromisoformat(x)
    for a,b in rs:
        if p(b)<p(a): raise ValueError
    out=[]
    for a,b in sorted(rs,key=lambda t:(t[0],t[1])):
        if out and p(a)<=p(out[-1][1])+timedelta(days=1):
            if p(b)>p(out[-1][1]): out[-1]=(out[-1][0],b)
        else: out.append((a,b))
    return [tuple(x) for x in out]
cases=[[('2026-04-01','2026-04-10'),('2026-04-11','2026-04-20')],
 [('2026-04-01','2026-04-10'),('2026-04-05','2026-04-07')],
 [('2026-06-01','2026-06-30'),('2026-04-01','2026-04-10')],
 [('2026-04-01','2026-04-01')],[],
 [('2026-04-01','2026-04-10'),('2026-04-12','2026-04-20')],
 [('2026-01-31','2026-02-01'),('2026-02-02','2026-02-03')]]
for c in cases:
    got=[tuple(x) for x in merge_ranges(list(c))]; exp=_r(list(c))
    assert got==exp, (c,got,exp)
try:
    merge_ranges([('2026-04-10','2026-04-01')]); raise AssertionError('no ValueError')
except ValueError: pass
print('ALL_PASS')
"""),

    _code("k06",
          "Write `def to_e164(s: str) -> str` normalising an Indian mobile "
          "number to '+91XXXXXXXXXX'. Accept spaces, hyphens, brackets and "
          "dots as separators anywhere, an optional '+91', '0091', '91' or a "
          "single leading '0' prefix, and require the ten national digits to "
          "begin with 6, 7, 8 or 9. Raise ValueError on anything else.",
          """
ok={'9876543210':'+919876543210','+91 98765 43210':'+919876543210',
 '0091-9876-543210':'+919876543210','098765 43210':'+919876543210',
 '91 (987) 654-3210':'+919876543210','  6123456789 ':'+916123456789',
 '7.8.9.0.1.2.3.4.5.6':'+917890123456','+919876543210':'+919876543210'}
for s,v in ok.items():
    got=to_e164(s); assert got==v, (s,got,v)
for s in ['5876543210','98765432','98765432101','','abcdefghij','+1 9876543210',
          '00919876543','0091587654321']:
    try:
        to_e164(s); raise AssertionError('accepted %r'%s)
    except ValueError: pass
print('ALL_PASS')
"""),
]

SQL_SCHEMA = """vendor(gstin TEXT PRIMARY KEY, name TEXT, state TEXT)
invoice(invoice_no TEXT PRIMARY KEY, gstin TEXT, invoice_date TEXT,
        amount_paise INTEGER, status TEXT)   -- status: paid|unpaid|disputed
line_item(invoice_no TEXT, item_code TEXT, qty INTEGER, rate_paise INTEGER)"""

SYS_SQL = ("You write SQLite. Reply with one fenced ```sql block containing a "
           "single read-only SELECT and nothing else. No prose, no explanation.")


def _sql(tid, user, gold):
    return {"id": tid, "kind": "sql", "category": "sql", "script": "latin",
            "system": SYS_SQL,
            "user": f"Schema:\n{SQL_SCHEMA}\n\n{user}",
            "gold_sql": gold, "max_tokens": 4000}


SQL_TASKS = [
    _sql("q01", "Vendor name and total unpaid amount in rupees, for vendors "
         "with at least one unpaid invoice, highest total first.",
         """SELECT v.name, SUM(i.amount_paise)/100.0 AS unpaid_rupees
            FROM invoice i JOIN vendor v ON v.gstin = i.gstin
            WHERE i.status = 'unpaid'
            GROUP BY v.gstin, v.name ORDER BY SUM(i.amount_paise) DESC"""),

    _sql("q02", "Reconciliation: list invoice_no where the invoice header "
         "amount does not equal the sum of qty * rate_paise over its line "
         "items. Include invoices that have no line items at all.",
         """SELECT i.invoice_no FROM invoice i
            LEFT JOIN line_item l ON l.invoice_no = i.invoice_no
            GROUP BY i.invoice_no, i.amount_paise
            HAVING COALESCE(SUM(l.qty * l.rate_paise), 0) <> i.amount_paise"""),

    _sql("q03", "For each state, the number of paid invoices and the total "
         "paid amount in paise, ordered by total descending then state "
         "ascending.",
         """SELECT v.state, COUNT(*) AS n, SUM(i.amount_paise) AS total
            FROM invoice i JOIN vendor v ON v.gstin = i.gstin
            WHERE i.status = 'paid'
            GROUP BY v.state ORDER BY total DESC, v.state ASC"""),

    _sql("q04", "Names of vendors that have no unpaid invoice, including any "
         "vendor with no invoices at all.",
         """SELECT v.name FROM vendor v
            WHERE NOT EXISTS (SELECT 1 FROM invoice i
                              WHERE i.gstin = v.gstin AND i.status = 'unpaid')"""),
]

SYS_JSON = ("Reply with one fenced ```json block and nothing else. No prose.")


def _check_j01(p):
    if not isinstance(p, dict):
        return False, "top level is not an object"
    want = {"invoice_no": "INV-2291", "gstin": "36AADCS0472N1Z8",
            "invoice_date": "2026-05-19", "amount_paise": 2772500,
            "status": "unpaid"}
    for key, value in want.items():
        if key not in p:
            return False, f"missing {key}"
        got = p[key]
        if key == "amount_paise":
            if not isinstance(got, int) or isinstance(got, bool):
                return False, "amount_paise is not an integer"
            if got != value:
                return False, f"amount_paise={got}, expected {value}"
        elif str(got).strip().upper() != str(value).upper():
            return False, f"{key}={got!r}, expected {value!r}"
    items = p.get("line_items")
    if not isinstance(items, list) or len(items) != 2:
        return False, "line_items is not a list of 2"
    norm = sorted((str(d.get("item_code", "")).upper(), d.get("qty"),
                   d.get("rate_paise")) for d in items if isinstance(d, dict))
    if norm != [("POLY-2", 25, 5000), ("POLY-7", 150, 17650)]:
        return False, f"line_items wrong: {norm}"
    return True, "ok"


def _check_j02(p):
    if not isinstance(p, dict):
        return False, "top level is not an object"
    rules = p.get("rules")
    if not isinstance(rules, list) or len(rules) != 3:
        return False, "rules is not a list of 3"
    allowed = {"QTY_MISMATCH", "RATE_MISMATCH", "GST_MISMATCH", "DUPLICATE",
               "OTHER"}
    seen = {}
    for rule in rules:
        if not isinstance(rule, dict):
            return False, "a rule is not an object"
        for key in ("reason_code", "threshold_paise", "route_to"):
            if key not in rule:
                return False, f"a rule is missing {key}"
        code = str(rule["reason_code"]).strip().upper()
        if code not in allowed:
            return False, f"reason_code {code!r} is not in the enum"
        if not isinstance(rule["threshold_paise"], int) or isinstance(
                rule["threshold_paise"], bool):
            return False, "threshold_paise is not an integer"
        seen[code] = rule["threshold_paise"]
    if set(seen) != {"QTY_MISMATCH", "RATE_MISMATCH", "DUPLICATE"}:
        return False, f"wrong reason codes: {sorted(seen)}"
    if seen != {"QTY_MISMATCH": 5000000, "RATE_MISMATCH": 100000,
                "DUPLICATE": 0}:
        return False, f"thresholds wrong: {seen}"
    return True, "ok"


JSON_TASKS = [
    {"id": "j01", "kind": "json", "category": "json", "script": "devanagari",
     "system": SYS_JSON, "max_tokens": 4000, "check": _check_j01,
     "user": """इस बिल को नीचे दिए गए ढाँचे में JSON बनाइए।

चालान संख्या INV-2291, दिनांक 19 मई 2026, विक्रेता GSTIN 36AADCS0472N1Z8।
दो मदें हैं: POLY-2, मात्रा 25, दर 50 रुपये प्रति नग; और POLY-7, मात्रा 150,
दर 176.50 रुपये प्रति नग। कुल राशि 27,725 रुपये। भुगतान अभी बाकी है।

Schema: {"invoice_no": string, "gstin": string, "invoice_date": "YYYY-MM-DD",
"amount_paise": integer, "status": one of "paid"|"unpaid"|"disputed",
"line_items": [{"item_code": string, "qty": integer, "rate_paise": integer}]}

All money fields are in paise, as integers."""},

    {"id": "j02", "kind": "json", "category": "json", "script": "latin",
     "system": SYS_JSON, "max_tokens": 4000, "check": _check_j02,
     "user": """Turn this policy into config.

"Quantity mismatches only need a ticket once the invoice is over fifty thousand
rupees, and those go to the warehouse team. Rate mismatches are tighter -- a
thousand rupees is enough -- and finance handles them. Duplicates always get
raised whatever the value, and finance takes those too."

Schema: {"rules": [{"reason_code": one of "QTY_MISMATCH"|"RATE_MISMATCH"|
"GST_MISMATCH"|"DUPLICATE"|"OTHER", "threshold_paise": integer,
"route_to": string}]}

Thresholds are in paise. Emit one rule per policy actually stated, and no
others."""},
]

ALL_TASKS = (TOOL_TASKS + ABSTAIN_TASKS + CHAIN_TASKS + INDIC_TASKS
             + CODE_TASKS + SQL_TASKS + JSON_TASKS)
