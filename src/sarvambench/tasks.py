"""30 scored tasks, all with mechanical checks.

Long-context documents are generated from fixed seeds, so runs are reproducible
and no third-party corpus is redistributed.

Filler lines are NOT numbered. The original version numbered them, which put
stray digits throughout the document and made bare-number answers unscoreable
(docs/CODE-AUDIT.md defect 1). tests/test_tasks.py asserts every long-context
answer occurs exactly once in its document.
"""
import random

JSON_SYS = "You output only a single JSON object. No prose, no markdown fences."

TRIAGE_SYS = (
    "You are a support triage system for an Indian consumer fintech app. "
    "Read the customer message and output only a single JSON object with keys: "
    '"category" (one of: payment_failure, kyc, refund, fraud, app_bug, account_access), '
    '"priority" (one of: low, medium, high), '
    '"escalate" (true or false). '
    "Set escalate to true ONLY IF the customer alleges fraud or unauthorised "
    "activity, OR money has left their account through a failed or misdirected "
    "transfer. Routine delays still in progress (KYC review, a refund already "
    "requested), app bugs and login problems are escalate false. "
    "No prose, no markdown fences."
)

LONG_SYS = ("Answer using only the document. Reply with the value alone, "
            "nothing else. Do not explain.")

# ---------------------------------------------------------------- code tasks
# Every check reads the model's own structure. Checks whose expected values
# also appear in the prompt were replaced, so echoing the question cannot pass
# (docs/CODE-AUDIT.md defect 8).
CODE_TASKS = [
    ("code-01",
     'Describe this signature as JSON with exactly this shape: '
     '{"name": <string>, "args": [<string>, ...], "returns": <string>}. '
     "Use bare type names as strings.\n\n"
     "def clamp(x: float, lo: float, hi: float) -> float:",
     {"type": "json_subset", "expected": {"name": "clamp", "returns": "float"}}),

    ("code-02", 'Return JSON {"result": <int>} for the number of distinct '
     "characters in 'mississippi'.",
     {"type": "json_subset", "expected": {"result": 4}}),

    ("code-03", "Write a Python one-liner that reverses a string s. "
     "Output only the code, no fences.",
     {"type": "regex", "pattern": r"s\s*\[\s*::\s*-\s*1\s*\]"}),

    ("code-04", 'Return JSON {"valid": true|false, "reason": "..."} for '
     'whether this JSON is valid: {"a": 1,}',
     {"type": "json_subset", "expected": {"valid": False}}),

    ("code-05", "A list has 1,000,000 ints. You need O(1) membership tests. "
     'Return JSON {"structure": "..."} naming the right Python structure.',
     {"type": "json_subset", "expected": {"structure": "set"}}),

    ("code-06", 'Return JSON {"status": <int>} for the correct HTTP status '
     "when a client sends a well-formed request the server understands but "
     "refuses to authorize, with a valid identity.",
     {"type": "json_subset", "expected": {"status": 403}}),

    # was contains_all ["count(", "orders", "paid"] -- all three appear in the
    # prompt. Now the model must report the aggregate it would use.
    ("code-07", "You must count rows in table orders where status is 'paid' "
     "and created_at falls in 2026. Return JSON "
     '{"aggregate": "<the SQL aggregate function name>", "rows_scanned_table": "<table>"}.',
     {"type": "json_subset", "expected": {"aggregate": "count"}}),

    ("code-08", 'Return JSON {"complexity": "O(...)"} for the time complexity '
     "of binary search on a sorted array of n elements.",
     {"type": "regex", "pattern": r"O\(\s*log\s*n\s*\)"}),

    # was contains_all ["id","user","ts"] -- all appear in the prompt. Now the
    # model must count them, which the prompt does not state.
    ("code-09", 'Return JSON {"count": <int>} for how many TOP-LEVEL keys this '
     'object has: {"id":1,"user":{"name":"a"},"ts":3}',
     {"type": "json_subset", "expected": {"count": 3}}),

    ("code-10", 'Return JSON {"bug": "...", "line": <int>} for this code:\n'
     "1: def avg(xs):\n2:     return sum(xs) / len(xs)\n3:\n"
     "Called with an empty list.",
     {"type": "json_subset", "expected": {"line": 2}}),
]

# ------------------------------------------------------- Hindi / Hinglish
# The escalation policy is stated in TRIAGE_SYS, so models are scored against
# a published rule rather than an unstated assumption.
HINDI_TASKS = [
    ("hindi-01", "मेरा UPI payment fail हो गया लेकिन पैसे कट गए। ₹4,500. कृपया तुरंत देखिए।",
     {"category": "payment_failure", "escalate": True}),
    ("hindi-02", "Bhai mera KYC pending hai 5 din se, kab tak hoga?",
     {"category": "kyc", "escalate": False}),
    ("hindi-03", "Someone used my account! ₹22,000 transfer hua jo maine nahi kiya. FRAUD!",
     {"category": "fraud", "escalate": True}),
    ("hindi-04", "App kholte hi crash ho raha hai, Android 14, latest version.",
     {"category": "app_bug", "escalate": False}),
    ("hindi-05", "Refund kab aayega? Order cancel kiye 10 din ho gaye. ₹1,299.",
     {"category": "refund", "escalate": False}),
    ("hindi-06", "मैं अपने अकाउंट में लॉगिन नहीं कर पा रहा, OTP नहीं आ रहा है।",
     {"category": "account_access", "escalate": False}),
    # Known contestable label: money left the account via a misdirected
    # transfer, so the stated policy makes this payment_failure + escalate.
    # Models often answer "refund". Reported as one contestable item, never
    # used to carry an accuracy claim.
    ("hindi-07", "Maine galti se wrong number pe ₹8,000 bhej diya. Reverse karwa do please urgent.",
     {"category": "payment_failure", "escalate": True}),
    ("hindi-08", "PAN card upload kiya tha but reject ho gaya, reason nahi bataya.",
     {"category": "kyc", "escalate": False}),
    ("hindi-09", "Unauthorized transactions dikh rahe hain pichhle 3 din se, total ₹51,000. Account freeze karo.",
     {"category": "fraud", "escalate": True}),
    ("hindi-10", "Transaction history load nahi ho rahi, blank screen aata hai.",
     {"category": "app_bug", "escalate": False}),
]

CONTESTABLE_TASKS = ["hindi-07"]

# ------------------------------------------------------------ long context
_FILLER = [
    "All merchant settlements are reconciled on a T+1 basis unless a dispute is open.",
    "Chargeback windows follow the scheme rules applicable in the cardholder's region.",
    "Refunds initiated before the afternoon cutoff are processed in the same settlement batch.",
    "KYC re-verification is triggered when a customer changes registered mobile number.",
    "Dormant accounts are flagged after a sustained period without a successful transaction.",
    "Transaction limits apply per calendar day and reset at midnight IST.",
    "Escalations are routed to the regional operations desk during business hours.",
    "Audit records are retained for the period required by applicable regulation.",
    "Partner banks reconcile nodal balances at the close of each business day.",
    "Service credits are applied to the following month's invoice where applicable.",
]

DOC_HEADER = "POLICY HANDBOOK (INTERNAL)\n\n"


def make_long_doc(seed, fact_sentence, target_chars=40000):
    """Deterministic filler with one fact buried mid-document.

    Lines carry no numbers: numbering scattered digits through the text and
    made bare-number answers unscoreable (docs/CODE-AUDIT.md defect 1).
    """
    rng = random.Random(seed)
    lines, n = [], 0
    while n < target_chars:
        s = rng.choice(_FILLER)
        lines.append(s)
        n += len(s) + 1
    lines.insert(len(lines) // 2, fact_sentence)
    return DOC_HEADER + "\n".join(lines)


# Answers are distinctive strings, not bare digits, so `exact_token` can
# anchor on them and tests can assert they occur exactly once.
_LONG_FACTS = [
    ("long-01", "The merchant dispute escalation code for cross-border card refunds is XB-4471.",
     "What is the merchant dispute escalation code for cross-border card refunds?", "XB-4471"),
    ("long-02", "Tier-3 merchants are charged a flat settlement fee of PAISE-37 per transaction.",
     "What flat settlement fee code applies to Tier-3 merchants?", "PAISE-37"),
    ("long-03", "The nodal account reconciliation cutoff is 23:45 IST on every working day.",
     "What is the nodal account reconciliation cutoff time?", "23:45"),
    ("long-04", "Customers in the Priority Plus tier receive a dedicated line on extension 8812.",
     "Which extension serves the Priority Plus tier?", "8812"),
    ("long-05", "Any refund above rupees 2,00,000 requires dual authorisation from the risk desk.",
     "Above what rupee amount does a refund require dual authorisation?", "2,00,000"),
    ("long-06", "The fraud hold period for first-time beneficiaries is HOLD-11H from creation.",
     "What is the fraud hold code for first-time beneficiaries?", "HOLD-11H"),
    ("long-07", "Chargeback representment packets must be filed under reference prefix RP-2026.",
     "What reference prefix is used for chargeback representment packets?", "RP-2026"),
    ("long-08", "The dormancy reactivation fee is recorded internally as FEE-149.",
     "What internal code records the dormancy reactivation fee?", "FEE-149"),
    ("long-09", "Settlement failures are retried under policy RETRY-SIX before manual review.",
     "Which retry policy applies to settlement failures?", "RETRY-SIX"),
    ("long-10", "The internal SLA for KYC document review is SLA-36WH.",
     "What is the internal SLA code for KYC document review?", "SLA-36WH"),
]


def build_tasks():
    """The 30 scored tasks, in a fixed order."""
    tasks = []
    for tid, prompt, check in CODE_TASKS:
        tasks.append({"id": tid, "category": "code", "script": "latin",
                      "system": JSON_SYS, "user": prompt,
                      "check": check, "max_tokens": 300})
    for tid, msg, expected in HINDI_TASKS:
        tasks.append({"id": tid, "category": "hindi", "script": "indic",
                      "system": TRIAGE_SYS, "user": msg,
                      "check": {"type": "json_subset", "expected": expected},
                      "max_tokens": 200})
    for i, (tid, fact, question, answer) in enumerate(_LONG_FACTS):
        doc = make_long_doc(seed=1000 + i, fact_sentence=fact)
        tasks.append({"id": tid, "category": "long", "script": "latin",
                      "system": LONG_SYS,
                      "user": f"{doc}\n\nQUESTION: {question}",
                      "check": {"type": "exact_token", "values": [answer],
                                "max_chars": 200},
                      "max_tokens": 256})
    return tasks


CATEGORIES = ["code", "hindi", "long"]
CATEGORY_TITLES = {
    "code": "English coding / structured output",
    "hindi": "Hindi and Hinglish triage",
    "long": "Long-context QA (~10K tokens)",
}
