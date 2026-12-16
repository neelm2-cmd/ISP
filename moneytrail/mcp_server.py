"""MoneyTrail as an MCP server: Claude asks, this code does the work (Session 6, Tools and MCP).

Every tool only READS the ledger. Nothing here imports, confirms, files, e-verifies or pays.
Start: .venv/bin/python -m moneytrail.mcp_server   (ledger: MONEYTRAIL_DB, default moneytrail.db)
"""
import os
from datetime import date
from typing import Annotated

from fastmcp import FastMCP
from pydantic import Field

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # so `fastmcp call moneytrail/mcp_server.py` finds the package too
from moneytrail import communicate, filing_guide, records_tax
from moneytrail.ledger import connect, fy_of

mcp = FastMCP("moneytrail")
TaxYear = Annotated[str, Field(pattern=r"^\d{4}-\d{2}$", description="Tax year like 2026-27. Leave empty for the current one.")]


def _db():
    path = os.environ.get("MONEYTRAIL_DB", "moneytrail.db")
    if not os.path.exists(path):
        raise ValueError(f"No ledger at {path}. Import a statement first: python -m moneytrail import <file> --account <name>")
    return connect(path)


def _year(tax_year):
    fy = tax_year or fy_of(date.today().isoformat())
    if int(fy[5:]) != (int(fy[:4]) + 1) % 100:  # gate 1: 2026-27 yes, 2026-29 no
        raise ValueError(f"'{fy}' is not a tax year. Use the form 2026-27.")
    return fy


def _run(tax_year):
    return records_tax.run(_db(), _year(tax_year))


@mcp.tool
def tax_estimate(tax_year: TaxYear = "") -> dict:
    """New-regime tax ESTIMATE for a salaried person in India, with every step (slabs, rebate, marginal relief, 4% cess),
    where salary came from, AIS mismatches and dates. Uses confirmed lines only. It is an estimate until Form 16, AIS/TIS,
    other income and tax credits are checked. If status is needs_review, no balance is given: tell the user what is missing."""
    r = _run(tax_year)
    tax = dict(r["tax"])
    if tax["status"] == "needs_review":  # gate 2: never hand out a confident balance built on missing inputs
        for k in ("balance_due", "total_tax", "after_rebate", "cess"):
            tax.pop(k, None)
    elif tax["taxable_income"] > 10 * max(tax["gross_salary"], 1):
        raise ValueError("Refusing to answer: other income is more than 10 times salary. The data is probably wrong.")
    return {"tax": tax, "ais_mismatches": r["mismatches"], "dates": r["deadlines"], "refer_to_ca": r["refer_to_ca"],
            "unconfirmed_lines_left_out": r["statement"]["unconfirmed_lines"],
            "advance_tax_rule": "Generally required when estimated tax payable after credits is Rs 10,000 or more."}


@mcp.tool
def tax_items(tax_year: TaxYear = "") -> list[dict]:
    """Lines that may matter for tax, each with its source file and row, possible treatment, why, and status
    (confirmed, suggested, needs_review). A bank payment is a hint, not proof."""
    return _run(tax_year)["items"]


@mcp.tool
def find_transactions(question: Annotated[str, Field(min_length=2, max_length=200)]) -> dict:
    """Find transactions from a plain question, e.g. 'What did I pay the electrician in March?'. Each line keeps its source."""
    f, rows = communicate.search(_db(), question, date.today())
    rows = [{k: r[k] for k in ("date", "amount", "description", "category", "source_file", "source_ref")} for r in rows[:50]]
    return {"searched_for": f, "lines": rows, "total": round(sum(r["amount"] for r in rows), 2)}


@mcp.tool
def alerts() -> list[str]:
    """What needs the user's attention: bills due, missing months, AIS mismatches, lines to confirm."""
    db = _db()
    return communicate.alerts(db, date.today(), records_tax.run(db, fy_of(date.today().isoformat())))


@mcp.tool
def filing_checklist(tax_year: TaxYear = "", answers: dict[str, bool | int] | None = None) -> dict:
    """Prepare-to-file checklist: questions to ask, documents, checks before submitting and the official portal.
    Names a return form only for a tax year whose official rules were verified. The user files, e-verifies and pays
    on the official portal themselves; never ask for passwords, OTPs, UPI PINs or card details."""
    fy = _year(tax_year)
    return filing_guide.build_filing_review(records_tax.run(_db(), fy), {"tax_year": fy, **(answers or {})})


if __name__ == "__main__":
    mcp.run()
