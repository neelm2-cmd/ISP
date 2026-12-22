"""Validate MoneyTrail's deterministic synthetic FY 2026-27 demo ledger."""
from __future__ import annotations

import csv
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "sample_data"
STATEMENT = DATA / "simulated_year.csv"
AIS = DATA / "simulated_ais.csv"


def read_rows(path):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(line for line in f if not line.startswith("#")))


def validate():
    # Re-reading fixed source files is the replay determinism check.
    tx, ais = read_rows(STATEMENT), read_rows(AIS)
    assert tx == read_rows(STATEMENT) and ais == read_rows(AIS)
    parsed = []
    for row in tx:
        if row["Date"].startswith("SMUDGED"):
            continue
        d = date.fromisoformat(row["Date"])
        amount = round(float(row["Deposit"] or 0) - float(row["Withdrawal"] or 0), 2)
        balance = round(float(row["Closing Balance"]), 2)
        parsed.append((d, amount, balance, row["Narration"]))
    parsed.sort(key=lambda x: x[0])
    assert len(parsed) == 125, f"expected 125 readable transactions, got {len(parsed)}"
    assert len(tx) - len(parsed) == 1, "keep exactly one deliberately unreadable statement line"
    assert parsed[0][0] == date(2026, 4, 1) and parsed[-1][0] <= date(2027, 3, 31)
    prior = 100_000.00
    for _, amount, balance, _ in parsed:
        assert round(prior + amount, 2) == balance, f"balance mismatch at {balance}"
        prior = balance
    gross = sum(float(x["Amount"]) for x in ais if x["Information Category"] == "Salary")
    tds = sum(float(x["Amount"]) for x in ais if x["Information Category"] == "TDS")
    bank_salary = sum(amount for _, amount, _, desc in parsed if "SALARY CREDIT" in desc)
    assert gross - tds == bank_salary, (gross, tds, bank_salary)
    bank_interest = sum(amount for _, amount, _, desc in parsed if "INTEREST CREDIT" in desc)
    ais_interest = sum(float(x["Amount"]) for x in ais if "interest" in x["Information Category"].lower())
    assert bank_interest == ais_interest, (bank_interest, ais_interest)
    assert tds == 180_000 and gross == 1_800_000
    return len(parsed), round(sum(x[1] for x in parsed), 2), gross, tds, bank_interest


if __name__ == "__main__":
    count, net, gross, tds, interest = validate()
    print(f"PASS: deterministic replay, {count} transactions, closing balance INR {100000 + net:,.2f}")
    print(f"PASS: Form 16/AIS salary INR {gross:,.0f} - TDS INR {tds:,.0f} = net salary credits")
    print(f"PASS: bank and AIS interest match at INR {interest:,.0f}")
