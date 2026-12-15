"""Agent 2 - Categorise: sorts spending, finds bills and subscriptions, tags tax items.

Everything it sets is a *suggestion* until the user confirms it. Tax figures use
only confirmed lines.
"""
import re
from datetime import date, timedelta
from statistics import median

from . import llm

# (keyword in description, category, tax_tag). First match wins, so specific rules go first.
RULES = [
    ("salary", "Salary", "income:salary"),
    ("sal cr", "Salary", "income:salary"),
    ("int.pd", "Interest", "income:interest"),
    ("interest", "Interest", "income:interest"),
    ("dividend", "Dividend", "income:dividend"),
    ("div ", "Dividend", "income:dividend"),
    ("rent", "Rent", "deduction:hra_rent"),
    ("lic", "Insurance", "deduction:80c_life_insurance"),
    ("ppf", "Investment", "deduction:80c_ppf"),
    ("elss", "Investment", "deduction:80c_elss"),
    ("health ins", "Insurance", "deduction:80d_health"),
    ("star health", "Insurance", "deduction:80d_health"),
    ("home loan", "Loan EMI", "deduction:home_loan"),
    ("emi", "Loan EMI", None),
    ("netflix", "Subscriptions", None),
    ("spotify", "Subscriptions", None),
    ("hotstar", "Subscriptions", None),
    ("prime", "Subscriptions", None),
    ("youtube", "Subscriptions", None),
    ("icloud", "Subscriptions", None),
    ("gym", "Subscriptions", None),
    ("electricity", "Bills", None),
    ("bescom", "Bills", None),
    ("torrent power", "Bills", None),
    ("airtel", "Bills", None),
    ("jio", "Bills", None),
    ("broadband", "Bills", None),
    ("gas", "Bills", None),
    ("credit card", "Card payment", None),
    ("cc payment", "Card payment", None),
    ("swiggy", "Food", None),
    ("zomato", "Food", None),
    ("blinkit", "Groceries", None),
    ("bigbasket", "Groceries", None),
    ("zepto", "Groceries", None),
    ("dmart", "Groceries", None),
    ("uber", "Travel", None),
    ("ola", "Travel", None),
    ("irctc", "Travel", None),
    ("petrol", "Fuel", None),
    ("amazon", "Shopping", None),
    ("flipkart", "Shopping", None),
    ("myntra", "Shopping", None),
    ("pharmacy", "Health", None),
    ("hospital", "Health", None),
    ("atm", "Cash", None),
]
CATEGORIES = sorted({c for _, c, _ in RULES} | {"Transfers", "Other"})
TAX_TAGS = sorted({t for _, _, t in RULES if t})


# Whole words only, so "TORRENT POWER" is not "rent" and "PREMIUM" is not "emi".
_PATTERNS = [(re.compile(r"\b" + re.escape(kw.strip()) + r"\b"), cat, tag) for kw, cat, tag in RULES]


def rule_for(description):
    d = description.lower()
    for pattern, cat, tag in _PATTERNS:
        if pattern.search(d):
            return cat, tag
    return None


AI_SCHEMA = {
    "type": "object",
    "properties": {
        "items": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "id": {"type": "integer"},
                    "category": {"type": "string", "enum": CATEGORIES},
                    "tax_tag": {"type": ["string", "null"], "enum": TAX_TAGS + [None]},
                },
                "required": ["id", "category", "tax_tag"],
                "additionalProperties": False,
            },
        }
    },
    "required": ["items"],
    "additionalProperties": False,
}


def _ask_claude(rows):
    lines = "\n".join(f"{r['id']}\t{r['amount']:+.2f}\t{r['description']}" for r in rows)
    out = llm.ask_json(
        "Categorise these Indian bank transactions (id, amount in INR, description). "
        "Use a tax_tag only when the line is clearly that income or deduction; otherwise null.\n\n" + lines,
        AI_SCHEMA,
    )
    return {i["id"]: (i["category"], i["tax_tag"]) for i in out["items"]}


def categorise(db):
    """Suggest a category for every new line. Returns counts."""
    new = [dict(r) for r in db.execute("SELECT id, description, amount FROM txns WHERE status='new'")]
    by_rule, unknown = {}, []
    for r in new:
        hit = rule_for(r["description"])
        if hit:
            by_rule[r["id"]] = hit
        else:
            unknown.append(r)
    by_ai = {}
    if unknown and llm.enabled():
        try:
            by_ai = _ask_claude(unknown)
        except Exception as e:  # Claude is optional: fall back to "Other" and tell the user
            print(f"  (Claude categorisation skipped: {e})")
    for r in unknown:
        by_rule[r["id"]] = by_ai.get(r["id"], ("Other", None))
    for tid, (cat, tag) in by_rule.items():
        db.execute("UPDATE txns SET category=?, tax_tag=?, status='suggested' WHERE id=?", (cat, tag, tid))
    db.commit()
    return {"suggested": len(by_rule), "by_rules": len(new) - len(unknown), "by_claude": len(by_ai)}


def confirm(db, ids=None):
    """The human checkpoint: confirm suggested lines (all, or the given ids)."""
    if ids:
        q = f"UPDATE txns SET status='confirmed' WHERE status='suggested' AND id IN ({','.join('?' * len(ids))})"
        cur = db.execute(q, ids)
    else:
        cur = db.execute("UPDATE txns SET status='confirmed' WHERE status='suggested'")
    db.commit()
    return cur.rowcount


def correct(db, tid, category, tax_tag=None):
    """User corrects a line. A correction is also a confirmation."""
    cur = db.execute("UPDATE txns SET category=?, tax_tag=?, status='confirmed' WHERE id=?", (category, tax_tag, tid))
    db.commit()
    return cur.rowcount


def merchant_key(description):
    """'UPI-NETFLIX COM-123456@ybl-...' -> 'netflix com'. Digits and refs removed."""
    d = re.sub(r"[^a-z ]", " ", description.lower())
    words = [w for w in d.split() if w not in {"upi", "pos", "neft", "imps", "ach", "nach", "debit", "ref", "to", "by", "ybl", "okaxis", "oksbi", "paytm", "of"} and len(w) > 1]
    return " ".join(words[:2])


def recurring(db):
    """Payments that repeat at a steady interval with a similar amount: bills and subscriptions."""
    groups = {}
    for r in db.execute("SELECT * FROM txns WHERE amount < 0 ORDER BY date"):
        groups.setdefault(merchant_key(r["description"]), []).append(dict(r))
    found = []
    for key, rows in groups.items():
        months = {r["date"][:7] for r in rows}
        if len(months) < 3 or not key:
            continue
        amounts = [-r["amount"] for r in rows]
        mid = median(amounts)
        if any(abs(a - mid) > 0.15 * mid for a in amounts):
            continue  # amounts vary too much: regular shopping, not a bill
        dates = [date.fromisoformat(r["date"]) for r in rows]
        gap = median((b - a).days for a, b in zip(dates, dates[1:]))
        last = rows[-1]
        found.append({
            "merchant": key,
            "category": last["category"],
            "amount": round(mid, 2),
            "every_days": gap,
            "times_seen": len(rows),
            "last_paid": last["date"],
            "next_due": (dates[-1] + timedelta(days=gap)).isoformat(),
            "source": f"{last['source_file']} {last['source_ref']}",
        })
    return sorted(found, key=lambda f: f["next_due"])
