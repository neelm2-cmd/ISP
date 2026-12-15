"""Agent 1 - Intake: reads statements and AIS into one ledger.

Only this agent reads documents. Each line keeps its source file and row/page.
Lines it cannot read clearly are returned for the user to check, never guessed.
"""
import base64
import re
import csv
import os
from datetime import datetime

from . import llm
from .ledger import fy_of

DATE_FORMATS = ("%d/%m/%y", "%d/%m/%Y", "%Y-%m-%d", "%d-%m-%Y", "%d-%b-%Y", "%d %b %Y")
# Header names after _norm(): HDFC, SBI, ICICI ("Withdrawal Amount (INR )") and Axis ("Tran Date", "DR").
DATE_COLS = ("date", "txn date", "tran date", "transaction date", "value date", "value dt")
DESC_COLS = ("narration", "description", "particulars", "remarks", "transaction remarks", "details")
DEBIT_COLS = ("withdrawal amt", "withdrawal amount", "withdrawal", "debit", "debit amount", "dr")
CREDIT_COLS = ("deposit amt", "deposit amount", "deposit", "credit", "credit amount", "cr")
AMOUNT_COLS = ("amount",)


def parse_date(text):
    text = (text or "").strip()
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(text, fmt).strftime("%Y-%m-%d")
        except ValueError:
            pass
    return None


def parse_amount(text):
    text = (text or "").replace(",", "").replace("₹", "").strip()
    if not text:
        return 0.0
    return float(text)


def _norm(h):
    return " ".join(re.sub(r"\(.*?\)|\.", " ", h.lower()).split())


def _pick(header, names):
    for i, h in enumerate(header):
        if _norm(h) in names:
            return i
    return None


def read_csv(path):
    """Returns (rows, unclear). rows: dicts with date, description, amount, source_ref."""
    with open(path, newline="", encoding="utf-8-sig") as f:
        lines = list(csv.reader(f))
    # Bank exports often have a preamble: the header is the first line with a date column.
    start = next((i for i, l in enumerate(lines) if _pick(l, DATE_COLS) is not None), None)
    if start is None:
        raise ValueError(f"{path}: no date column found")
    header = lines[start]
    d, n = _pick(header, DATE_COLS), _pick(header, DESC_COLS)
    dr, cr, amt = _pick(header, DEBIT_COLS), _pick(header, CREDIT_COLS), _pick(header, AMOUNT_COLS)
    if n is None or (amt is None and dr is None and cr is None):
        raise ValueError(f"{path}: need a description column and amount or debit/credit columns")

    rows, unclear = [], []
    for rownum, line in enumerate(lines[start + 1:], start=start + 2):
        if not any(c.strip() for c in line):
            continue
        cell = lambda i: line[i] if i is not None and i < len(line) else ""
        date = parse_date(cell(d))
        try:
            amount = parse_amount(cell(amt)) if amt is not None else parse_amount(cell(cr)) - parse_amount(cell(dr))
        except ValueError:
            amount = None
        if not date or amount is None or amount == 0:
            unclear.append({"source_ref": f"row {rownum}", "raw": ",".join(line)})
            continue
        rows.append({"date": date, "description": cell(n).strip(), "amount": amount, "source_ref": f"row {rownum}"})
    return rows, unclear


PDF_SCHEMA = {
    "type": "object",
    "properties": {
        "rows": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "date": {"type": "string", "description": "YYYY-MM-DD"},
                    "description": {"type": "string"},
                    "amount": {"type": "number", "description": "positive = money in, negative = money out"},
                    "page": {"type": "integer"},
                    "clear": {"type": "boolean", "description": "false if any field was hard to read"},
                },
                "required": ["date", "description", "amount", "page", "clear"],
                "additionalProperties": False,
            },
        }
    },
    "required": ["rows"],
    "additionalProperties": False,
}


def read_pdf(path):
    if not llm.enabled():
        raise RuntimeError("Reading PDF statements needs Claude: set ANTHROPIC_API_KEY, or export the statement as CSV")
    with open(path, "rb") as f:
        data = base64.standard_b64encode(f.read()).decode()
    out = llm.ask_json(
        [
            {"type": "document", "source": {"type": "base64", "media_type": "application/pdf", "data": data}},
            {"type": "text", "text": "This is a bank or card statement. List every transaction exactly as printed. "
                                     "Do not invent or fix numbers; mark a row clear=false if unsure."},
        ],
        PDF_SCHEMA,
        effort="medium",
    )
    rows, unclear = [], []
    for i, r in enumerate(out["rows"]):
        ref = f"page {r['page']} line {i + 1}"
        if r["clear"] and parse_date(r["date"]) and r["amount"]:
            rows.append({"date": parse_date(r["date"]), "description": r["description"], "amount": r["amount"], "source_ref": ref})
        else:
            unclear.append({"source_ref": ref, "raw": f"{r['date']} {r['description']} {r['amount']}"})
    return rows, unclear


def import_statement(db, path, account):
    rows, unclear = read_pdf(path) if path.lower().endswith(".pdf") else read_csv(path)
    src = os.path.basename(path)
    added = 0
    for r in rows:
        cur = db.execute(
            "INSERT OR IGNORE INTO txns (account, date, description, amount, source_file, source_ref) VALUES (?,?,?,?,?,?)",
            (account, r["date"], r["description"], r["amount"], src, r["source_ref"]),
        )
        added += cur.rowcount
    db.commit()
    dates = sorted(r["date"] for r in rows)
    return {"added": added, "skipped_duplicates": len(rows) - added, "unclear": unclear,
            "from": dates[0] if dates else None, "to": dates[-1] if dates else None}


def missing_months(db):
    """{account: ["2026-07", ...]} months with no lines between an account's first and last month."""
    out = {}
    for acc, lo, hi in db.execute("SELECT account, MIN(substr(date,1,7)), MAX(substr(date,1,7)) FROM txns GROUP BY account"):
        have = {r[0] for r in db.execute("SELECT DISTINCT substr(date,1,7) FROM txns WHERE account=?", (acc,))}
        y, m, gaps = int(lo[:4]), int(lo[5:]), []
        while f"{y}-{m:02d}" < hi:
            if f"{y}-{m:02d}" not in have:
                gaps.append(f"{y}-{m:02d}")
            y, m = (y + 1, 1) if m == 12 else (y, m + 1)
        if gaps:
            out[acc] = gaps
    return out


AIS_TYPES = {"salary": "salary", "interest": "interest", "dividend": "dividend", "rent": "rent", "tds": "tds"}


def import_ais(db, path):
    """AIS exported as CSV with columns: Date, Information Category, Source, Amount."""
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        src, added, unclear = os.path.basename(path), 0, []
        for rownum, r in enumerate(reader, start=2):
            r = {k.strip().lower(): (v or "").strip() for k, v in r.items()}
            kind = next((v for k, v in AIS_TYPES.items() if k in r.get("information category", "").lower()), None)
            date = parse_date(r.get("date"))
            try:
                amount = parse_amount(r.get("amount"))
            except ValueError:
                amount = None
            if not kind or not date or not amount:
                unclear.append({"source_ref": f"row {rownum}", "raw": str(r)})
                continue
            cur = db.execute(
                "INSERT OR IGNORE INTO ais (fy, info_type, source, amount, source_file, source_ref) VALUES (?,?,?,?,?,?)",
                (fy_of(date), kind, r.get("source", ""), amount, src, f"row {rownum}"),
            )
            added += cur.rowcount
    db.commit()
    return {"added": added, "unclear": unclear}
