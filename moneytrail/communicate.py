"""Agent 4 - Communicate: alerts, answers to searches, review packs.

It cannot change any number: it only reads the ledger and Records & Tax output.
Claude (optional) only turns a question into a search filter; the amounts shown
always come straight from the ledger.
"""
from datetime import date, timedelta

from . import llm
from .categorise import CATEGORIES, recurring
from .intake import missing_months

MONTHS = {m: i for i, m in enumerate(
    ["january", "february", "march", "april", "may", "june", "july", "august",
     "september", "october", "november", "december"], start=1)}
MONTHS.update({k[:3]: v for k, v in list(MONTHS.items())})
STOP = {"what", "did", "i", "pay", "paid", "the", "in", "on", "for", "to", "my", "how", "much", "show", "me",
        "spend", "spent", "a", "an", "of", "find", "when", "last", "all", "payments", "payment", "?"}


def alerts(db, today, tax_result=None, days_ahead=7):
    out = []
    soon = today + timedelta(days=days_ahead)
    for r in recurring(db):
        due = date.fromisoformat(r["next_due"])
        if today <= due <= soon:
            out.append(f"BILL DUE {r['next_due']}: {r['merchant']} about Rs {r['amount']:,.0f} (seen {r['times_seen']}x, last {r['last_paid']})")
        elif due < today - timedelta(days=r["every_days"]):
            out.append(f"STOPPED? {r['merchant']} (Rs {r['amount']:,.0f} every ~{r['every_days']:.0f} days) not seen since {r['last_paid']}")
    subs = [r for r in recurring(db) if r["category"] == "Subscriptions"]
    if subs:
        yearly = sum(r["amount"] * 365 / max(r["every_days"], 1) for r in subs)
        out.append(f"SUBSCRIPTIONS: {len(subs)} active, about Rs {yearly:,.0f} a year - " + ", ".join(r["merchant"] for r in subs))
    for acc, gaps in missing_months(db).items():
        out.append(f"MISSING MONTHS: {acc} has no lines for {', '.join(gaps)} - upload those statements, or the tax estimate will be off")
    n = db.execute("SELECT COUNT(*) FROM txns WHERE status='suggested'").fetchone()[0]
    if n:
        out.append(f"TO CHECK: {n} categories waiting for you to confirm (tax figures use confirmed lines only)")
    if tax_result:
        if tax_result["tax"].get("status") == "needs_review":
            out.append("TAX: calculation needs review - " + "; ".join(tax_result["tax"]["needs_review"]))
        for d in tax_result["deadlines"]:
            if not d["date"]:
                continue
            dd = date.fromisoformat(d["date"])
            if today <= dd <= today + timedelta(days=30):
                amt = f" - Rs {d['amount_cumulative']:,} in total" if "amount_cumulative" in d else ""
                out.append(f"TAX DEADLINE {d['date']}: {d['what']}{amt}")
        for m in tax_result["mismatches"]:
            out.append(f"AIS MISMATCH ({m['type']}): AIS Rs {m['ais']:,.0f} vs your records Rs {m['your_records']:,.0f}")
        for r in tax_result["refer_to_ca"]:
            out.append(f"SEE A CA: {r}")
    return out


QUERY_SCHEMA = {
    "type": "object",
    "properties": {
        "keywords": {"type": "array", "items": {"type": "string"}, "description": "words likely in the bank description"},
        "category": {"type": ["string", "null"], "enum": CATEGORIES + [None]},
        "date_from": {"type": ["string", "null"], "description": "YYYY-MM-DD"},
        "date_to": {"type": ["string", "null"], "description": "YYYY-MM-DD"},
    },
    "required": ["keywords", "category", "date_from", "date_to"],
    "additionalProperties": False,
}


def _rule_filter(question, today):
    words = [w.strip("?.,!\"'").lower() for w in question.split()]
    f = {"keywords": [], "category": None, "date_from": None, "date_to": None}
    for w in words:
        if w in MONTHS:
            m = MONTHS[w]
            y = today.year if m <= today.month else today.year - 1  # most recent such month
            last = (date(y + (m == 12), m % 12 + 1, 1) - timedelta(days=1)).day
            f["date_from"], f["date_to"] = f"{y}-{m:02d}-01", f"{y}-{m:02d}-{last:02d}"
        elif w.title() in CATEGORIES:
            f["category"] = w.title()
        elif w and w not in STOP and not w.isdigit():
            f["keywords"].append(w)
    return f


def search(db, question, today):
    f = None
    if llm.enabled():
        try:
            f = llm.ask_json(f"Today is {today}. Turn this question about the user's bank transactions into a search "
                             f"filter. Question: {question}", QUERY_SCHEMA)
        except Exception as e:
            print(f"  (Claude search skipped: {e})")
    f = f or _rule_filter(question, today)
    sql, args = "SELECT * FROM txns WHERE 1=1", []
    if f["date_from"]:
        sql, args = sql + " AND date >= ?", args + [f["date_from"]]
    if f["date_to"]:
        sql, args = sql + " AND date <= ?", args + [f["date_to"]]
    if f["category"]:
        sql, args = sql + " AND category = ?", args + [f["category"]]
    if f["keywords"]:
        sql += " AND (" + " OR ".join("LOWER(description) LIKE ?" for _ in f["keywords"]) + ")"
        args += [f"%{k.lower()}%" for k in f["keywords"]]
    rows = [dict(r) for r in db.execute(sql + " ORDER BY date", args)]
    return f, rows


def review_pack(result, path):
    """A Markdown pack for the user (or their CA). Every figure comes from Records & Tax."""
    st, tax = result["statement"], result["tax"]
    L = [f"# MoneyTrail review pack - FY {st['fy']}", "",
         "Prepared by MoneyTrail. **You file, e-verify and pay yourself.** Check every line before using it.", ""]
    if st["unconfirmed_lines"]:
        L += [f"> {st['unconfirmed_lines']} lines are not confirmed yet and are left out of every figure below.", ""]
    L += ["## Income statement (confirmed lines)", "", "| Income | Amount (Rs) | Lines | Source |", "|---|---:|---:|---|"]
    for k, v in st["income"].items():
        L.append(f"| {k} | {v['total']:,.2f} | {v['lines']} | {v['sources'][:120]} |")
    L += ["", "## Tax estimate (new regime)", ""]
    if tax.get("status") == "needs_review":
        L += ["**Calculation needs review:** " + "; ".join(tax["needs_review"]), ""]
    L += ["An estimate until Form 16, AIS/TIS, other income and tax credits are checked.", "", "| Step | Rs |", "|---|---:|"]
    for k in ("gross_salary", "standard_deduction", "other_income", "taxable_income", "slab_tax",
              "rebate", "marginal_relief", "after_rebate", "cess", "total_tax", "tds_already_paid", "balance_due"):
        L.append(f"| {k.replace('_', ' ')} | {tax[k]:,.0f} |")
    L += ["", f"Salary taken from: {tax['salary_source']}", "",
          "Advance tax is generally required when estimated tax payable after credits is Rs 10,000 or more. " + (
              "On these inputs it may be due." if tax["balance_due"] >= 10000 else "Likely no advance tax due based on these inputs (not a guarantee)."), ""]
    if st["deductions_seen"]:
        L += ["## Claims seen (Form 124 goes to your employer with proofs; check with payroll which claims they can consider)", ""]
        L += [f"- {k}: Rs {v['total']:,.0f} ({v['lines']} payments)" for k, v in st["deductions_seen"].items()] + [""]
    L += ["## AIS check", ""]
    L += [f"- **{m['type']}**: AIS Rs {m['ais']:,.0f}, your records Rs {m['your_records']:,.0f}. "
          f"Confirm with the bank or give feedback on the Compliance Portal." for m in result["mismatches"]] or ["- No mismatches found."]
    L += ["", "## Deadlines", ""] + [f"- {d['date'] or d['when']}: {d['what']}" + (f" (Rs {d['amount_cumulative']:,})" if "amount_cumulative" in d else "") for d in result["deadlines"]]
    if result["refer_to_ca"]:
        L += ["", "## Refer to a CA", ""] + [f"- {r}" for r in result["refer_to_ca"]]
    with open(path, "w") as f:
        f.write("\n".join(L) + "\n")
    return path
