"""Agent 3 - Records & Tax: income statement, tax estimate, deadlines.

Fixed code only: no AI model, no internet. Uses confirmed ledger lines and AIS.
When tax law changes, only this file changes.

Scope (version one): salaried person, new tax regime, ITR-1/ITR-2. Business income,
F&O, crypto, foreign assets and income above Rs 50 lakh (surcharge) are referred to a CA.
"""
import re
from datetime import date

from .ledger import fy_bounds

# New regime slabs for tax year 2026-27 (Income-tax Act, 2025; same as Finance Act 2025).
# shortcut: one year's rules hard-coded, add a table per year when the next budget changes them.
SLABS = [(400_000, 0.00), (800_000, 0.05), (1_200_000, 0.10), (1_600_000, 0.15),
         (2_000_000, 0.20), (2_400_000, 0.25), (float("inf"), 0.30)]
STANDARD_DEDUCTION = 75_000
REBATE_LIMIT = 1_200_000      # no tax up to this taxable income (rebate, with marginal relief above it)
CESS = 0.04
ADVANCE_TAX_THRESHOLD = 10_000
CA_REFERRAL_INCOME = 5_000_000
MISMATCH_TOLERANCE = 100


def slab_tax(taxable):
    tax, lower = 0.0, 0
    for upper, rate in SLABS:
        if taxable > lower:
            tax += (min(taxable, upper) - lower) * rate
        lower = upper
    return tax


def tax_new_regime(gross_salary, other_income):
    """Total tax (with 4% cess) for the year. Returns a dict that shows each step."""
    std = min(STANDARD_DEDUCTION, gross_salary)
    taxable = max(0.0, gross_salary - std + other_income)
    before_rebate = slab_tax(taxable)
    rebate = before_rebate if taxable <= REBATE_LIMIT else 0.0
    # marginal relief: tax may not exceed the income above the rebate limit
    relief = max(0.0, before_rebate - (taxable - REBATE_LIMIT)) if taxable > REBATE_LIMIT else 0.0
    after_rebate = before_rebate - rebate - relief
    total = round(after_rebate * (1 + CESS))
    return {"gross_salary": gross_salary, "standard_deduction": std, "other_income": other_income,
            "taxable_income": taxable, "slab_tax": round(before_rebate), "rebate": round(rebate), "marginal_relief": round(relief),
            "after_rebate": round(after_rebate),
            "cess": round(after_rebate * CESS), "total_tax": total}


def income_statement(db, fy):
    start, end = fy_bounds(fy)
    rows = db.execute(
        "SELECT tax_tag, SUM(amount) total, COUNT(*) n, GROUP_CONCAT(source_file || ' ' || source_ref, '; ') refs "
        "FROM txns WHERE status='confirmed' AND date BETWEEN ? AND ? AND tax_tag LIKE 'income:%' GROUP BY tax_tag",
        (start, end),
    ).fetchall()
    deductions = db.execute(
        "SELECT tax_tag, -SUM(amount) total, COUNT(*) n FROM txns "
        "WHERE status='confirmed' AND date BETWEEN ? AND ? AND tax_tag LIKE 'deduction:%' GROUP BY tax_tag",
        (start, end),
    ).fetchall()
    spend = db.execute(
        "SELECT category, -SUM(amount) total FROM txns WHERE status='confirmed' AND amount < 0 "
        "AND date BETWEEN ? AND ? GROUP BY category ORDER BY total DESC",
        (start, end),
    ).fetchall()
    unconfirmed = db.execute(
        "SELECT COUNT(*) FROM txns WHERE status!='confirmed' AND date BETWEEN ? AND ?", (start, end)
    ).fetchone()[0]
    return {
        "fy": fy,
        "income": {r["tax_tag"].split(":")[1]: {"total": r["total"], "lines": r["n"], "sources": r["refs"]} for r in rows},
        "deductions_seen": {r["tax_tag"].split(":")[1]: {"total": r["total"], "lines": r["n"]} for r in deductions},
        "spending": {r["category"]: r["total"] for r in spend},
        "unconfirmed_lines": unconfirmed,
    }


def ais_totals(db, fy):
    return {r["info_type"]: r["total"] for r in
            db.execute("SELECT info_type, SUM(amount) total FROM ais WHERE fy=? GROUP BY info_type", (fy,))}


def ais_mismatches(statement, ais):
    """AIS entries that do not match the user's own records."""
    out = []
    for kind in ("interest", "dividend", "rent"):
        mine = statement["income"].get(kind, {}).get("total", 0.0)
        theirs = ais.get(kind, 0.0)
        if abs(mine - theirs) > MISMATCH_TOLERANCE:
            out.append({"type": kind, "your_records": mine, "ais": theirs, "difference": round(theirs - mine, 2)})
    if "salary" in ais:
        net_in_bank = statement["income"].get("salary", {}).get("total", 0.0)
        expected_net = ais["salary"] - ais.get("tds", 0.0)
        if net_in_bank < expected_net * 0.85:  # PF and other payroll deductions explain a small gap
            out.append({"type": "salary", "your_records": net_in_bank, "ais": ais["salary"],
                        "difference": round(expected_net - net_in_bank, 2),
                        "note": "bank credits are well below AIS salary minus TDS - check Form 16"})
    return out


# What each tax tag may mean. A bank line is a hint, never proof: deductions always need the user's own check.
TREATMENT = {
    "income:salary": ("Salary", "A credit from your employer. Tax uses the gross salary in Form 16 / AIS, not take-home pay."),
    "income:interest": ("Income from other sources: interest", "Bank or deposit interest is taxable."),
    "income:dividend": ("Income from other sources: dividend", "Dividends are taxable in your hands."),
    "income:rent": ("Income from house property", "Rent you receive may be taxable."),
    "income:other": ("Other income (you confirmed)", "You told MoneyTrail this money is income."),
    "deduction:hra_rent": ("HRA claim (old regime, via employer)", "Rent you pay may reduce tax under the old regime. Needs rent receipts; landlord PAN if rent is above Rs 1 lakh a year."),
    "deduction:80c_life_insurance": ("80C: life insurance (old regime only)", "Looks like a premium. Counts only if the policy is for you, your spouse or children. Keep the receipt."),
    "deduction:80c_ppf": ("80C: PPF (old regime only)", "Looks like a PPF deposit. Keep the passbook entry."),
    "deduction:80c_elss": ("80C: ELSS (old regime only)", "Looks like an ELSS purchase. Keep the fund statement."),
    "deduction:80d_health": ("80D: health insurance (old regime only)", "Looks like a health premium. Counts only for you or your family. Keep the receipt."),
    "deduction:home_loan": ("Home-loan interest (old regime)", "Only the interest part counts, shown on the lender's certificate, not the whole EMI."),
}
NOT_INCOME = re.compile(r"\b(refund|reversal|reversed|cashback|return)\b", re.I)
REVIEW_CREDIT = 5_000  # money in at or above this, with no tax meaning yet, is shown for review


def tax_items(db, fy, ais=None):
    """Agent 3's suggestions: each tax-relevant line with its source, treatment, reason and status.

    status: confirmed (the user said so), suggested (rule match, likely right), needs_review (a bank line alone can't tell).
    """
    start, end = fy_bounds(fy)
    ais = ais_totals(db, fy) if ais is None else ais
    out = []
    for r in db.execute("SELECT * FROM txns WHERE date BETWEEN ? AND ? ORDER BY date", (start, end)):
        src = f"{r['source_file']} {r['source_ref']}"
        tag, confirmed = r["tax_tag"], r["status"] == "confirmed"
        if tag in TREATMENT:
            treatment, why = TREATMENT[tag]
            kind = tag.split(":")[1]
            if kind in ais:
                why += f" Your AIS also lists {kind}: it is counted once, and differences show as an AIS mismatch."
            status = "confirmed" if confirmed else ("needs_review" if tag.startswith("deduction:") else "suggested")
        elif r["amount"] > 0 and NOT_INCOME.search(r["description"]):
            treatment, why, status = "Refund, not income", "Looks like money given back for a purchase, so it is not taxed.", "confirmed" if confirmed else "suggested"
        elif r["amount"] >= REVIEW_CREDIT and not tag:
            if confirmed:
                continue  # the user already said this is not income
            treatment = "Money in: not counted as income yet"
            why = "Could be a transfer from your own account, a gift, a loan repaid, or income. Tell MoneyTrail which."
            status = "needs_review"
        else:
            continue  # spending, card bill payments and own-account transfers out: not tax items, and not counted twice
        out.append({"id": r["id"], "source": src, "date": r["date"], "description": r["description"], "amount": r["amount"],
                    "treatment": treatment, "why": why, "status": status})
    labels = {"salary": "Salary (gross, from Form 16 / 24Q)", "tds": "Tax already deducted (TDS)", "interest": "Interest reported to the tax department",
              "dividend": "Dividend reported to the tax department", "rent": "Rent reported to the tax department"}
    for r in db.execute("SELECT * FROM ais WHERE fy=? ORDER BY id", (fy,)):
        out.append({"id": None, "source": f"AIS {r['source_file']} {r['source_ref']}", "date": None, "description": r["source"],
                    "amount": r["amount"], "treatment": labels.get(r["info_type"], r["info_type"]),
                    "why": "From your AIS (the tax department's record). Check it against Form 16 and your bank.", "status": "suggested"})
    return out


PORTAL_URL = "https://www.incometax.gov.in/iec/foportal/"


def deadlines(fy, tax_due_after_tds):
    start = int(fy[:4])
    items = []
    if tax_due_after_tds >= ADVANCE_TAX_THRESHOLD:
        for d, pct in ((date(start, 6, 15), 15), (date(start, 9, 15), 45), (date(start, 12, 15), 75), (date(start + 1, 3, 15), 100)):
            items.append({"date": d.isoformat(), "what": f"Advance tax: {pct}% paid by now",
                          "amount_cumulative": round(tax_due_after_tds * pct / 100)})
    # The official due date and forms for the year are not announced yet, so no exact date is given.
    items.append({"date": None, "when": f"July {start + 1} (expected)",
                  "what": f"Income tax return for {fy}; check {PORTAL_URL} for the exact due date"})
    return items


def run(db, fy):
    st = income_statement(db, fy)
    ais = ais_totals(db, fy)
    # Bank salary is net pay; AIS (from Form 16 / 24Q) has gross salary, so prefer it.
    # Bank credits are take-home pay, so gross salary comes only from AIS (Form 16 / 24Q).
    needs = [f"{k} missing: add your AIS or Form 16" for k in ("salary", "tds") if k not in ais]
    salary_to_date = ais.get("salary", 0.0)
    # Mid-year, project salary to 12 months from the months actually paid so far.
    start, end = fy_bounds(fy)
    months_paid = db.execute(
        "SELECT COUNT(DISTINCT substr(date, 1, 7)) FROM txns WHERE status='confirmed' "
        "AND tax_tag='income:salary' AND date BETWEEN ? AND ?", (start, end)).fetchone()[0]
    months_paid = min(max(months_paid, 1), 12)
    gross_salary = salary_to_date * 12 / months_paid
    other = sum(st["income"].get(k, {}).get("total", 0.0) for k in ("interest", "dividend", "rent", "other"))
    tax = tax_new_regime(gross_salary, other)
    # The employer keeps deducting TDS every month, so project it like salary, or advance tax is overstated.
    tds = ais.get("tds", 0.0) * 12 / months_paid
    tax["status"], tax["needs_review"] = ("needs_review" if needs else "estimate"), needs
    tax["salary_source"] = ("AIS (gross)" if "salary" in ais else "missing - not taken from bank credits") + (
        f", {months_paid} months paid so far, projected to 12" if months_paid < 12 else "")
    tax["tds_already_paid"] = tds
    tax["balance_due"] = max(0, tax["total_tax"] - tds)
    refer = []
    if tax["taxable_income"] > CA_REFERRAL_INCOME:
        refer.append("Income above Rs 50 lakh: surcharge applies, not covered in version one")
    return {"statement": st, "ais": ais, "tax": tax, "mismatches": ais_mismatches(st, ais),
            "deadlines": deadlines(fy, tax["balance_due"]), "refer_to_ca": refer, "items": tax_items(db, fy, ais)}
