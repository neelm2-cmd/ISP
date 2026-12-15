"""The one ledger every agent reads and writes: a local SQLite file."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS txns (
    id          INTEGER PRIMARY KEY,
    account     TEXT NOT NULL,
    date        TEXT NOT NULL,          -- YYYY-MM-DD
    description TEXT NOT NULL,
    amount      REAL NOT NULL,          -- + money in, - money out
    source_file TEXT NOT NULL,
    source_ref  TEXT NOT NULL,          -- CSV row number or PDF page, so every figure links to its statement
    category    TEXT,
    tax_tag     TEXT,
    status      TEXT NOT NULL DEFAULT 'new',   -- new -> suggested -> confirmed
    UNIQUE (account, source_file, source_ref)
);
CREATE TABLE IF NOT EXISTS ais (
    id          INTEGER PRIMARY KEY,
    fy          TEXT NOT NULL,          -- e.g. 2026-27
    info_type   TEXT NOT NULL,          -- salary | interest | dividend | rent | tds
    source      TEXT NOT NULL,
    amount      REAL NOT NULL,
    source_file TEXT NOT NULL,
    source_ref  TEXT NOT NULL,
    UNIQUE (source_file, source_ref)
);
"""


def connect(path="moneytrail.db"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def fy_of(date):
    """Indian financial year of a YYYY-MM-DD date: April to March."""
    y, m = int(date[:4]), int(date[5:7])
    start = y if m >= 4 else y - 1
    return f"{start}-{str(start + 1)[2:]}"


def fy_bounds(fy):
    start = int(fy[:4])
    return f"{start}-04-01", f"{start + 1}-03-31"
