"""Run: python -m unittest discover tests   (no API key needed; Claude is switched off)."""
import os
import unittest
from datetime import date
from pathlib import Path

os.environ["MONEYTRAIL_AI"] = "0"

from moneytrail import categorise, communicate, intake, records_tax
from moneytrail.ledger import connect, fy_of

SAMPLE = Path(__file__).resolve().parent.parent / "sample_data"


class TaxRules(unittest.TestCase):
    """Records & Tax against worked examples (new regime, tax year 2026-27)."""

    def total(self, salary, other=0):
        return records_tax.tax_new_regime(salary, other)["total_tax"]

    def test_zero_tax_up_to_12_lakh_taxable(self):
        self.assertEqual(self.total(1_275_000), 0)  # 12.75L salary - 75k standard deduction = 12L

    def test_marginal_relief_just_above_12_lakh(self):
        # slab tax 61,500 but tax may not exceed the 10,000 above 12L; +4% cess
        self.assertEqual(self.total(0, 1_210_000), 10_400)

    def test_slab_examples(self):
        self.assertEqual(self.total(0, 1_600_000), 124_800)
        self.assertEqual(self.total(0, 2_400_000), 312_000)
        self.assertEqual(self.total(0, 3_000_000), 499_200)

    def test_standard_deduction_capped_at_salary(self):
        self.assertEqual(records_tax.tax_new_regime(50_000, 0)["standard_deduction"], 50_000)

    def test_fy(self):
        self.assertEqual(fy_of("2026-03-31"), "2025-26")
        self.assertEqual(fy_of("2026-04-01"), "2026-27")


class Pipeline(unittest.TestCase):
    def setUp(self):
        self.db = connect(":memory:")
        self.r = intake.import_statement(self.db, str(SAMPLE / "hdfc_savings_sample.csv"), "HDFC")
        intake.import_ais(self.db, str(SAMPLE / "ais_sample.csv"))
        categorise.categorise(self.db)

    def test_intake_links_lines_and_flags_unclear(self):
        self.assertEqual(self.r["added"], 135)
        self.assertEqual(len(self.r["unclear"]), 1)  # the smudged line goes to the user, not the ledger
        again = intake.import_statement(self.db, str(SAMPLE / "hdfc_savings_sample.csv"), "HDFC")
        self.assertEqual(again["added"], 0)
        self.assertEqual(intake.missing_months(self.db), {})  # sample covers every month

    def test_icici_axis_headers_and_missing_months(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            icici, axis = Path(d, "icici.csv"), Path(d, "axis.csv")
            icici.write_text('Value Date,Transaction Date,Transaction Remarks,Withdrawal Amount (INR ),Deposit Amount (INR ),Balance (INR )\n'
                             '01/04/2026,01/04/2026,UPI/SWIGGY,450.00,0,1000\n01/07/2026,01/07/2026,NEFT SALARY,0,50000,51000\n')
            axis.write_text('Tran Date,CHQNO,PARTICULARS,DR,CR,BAL\n05-04-2026,,ZOMATO,300,,700\n')
            r = intake.import_statement(self.db, str(icici), "ICICI")
            self.assertEqual((r["added"], r["from"], r["to"]), (2, "2026-04-01", "2026-07-01"))
            self.assertEqual(intake.import_statement(self.db, str(axis), "Axis")["added"], 1)
        self.assertEqual(intake.missing_months(self.db), {"ICICI": ["2026-05", "2026-06"]})
        self.assertTrue(any("MISSING MONTHS: ICICI" in a for a in communicate.alerts(self.db, date(2026, 12, 1))))

    def test_whole_word_rules(self):
        self.assertEqual(categorise.rule_for("BILLDESK-TORRENT POWER ELECTRICITY")[0], "Bills")
        self.assertEqual(categorise.rule_for("NACH-LIC OF INDIA PREMIUM")[0], "Insurance")
        self.assertEqual(categorise.rule_for("UPI-LANDLORD-RENT")[1], "deduction:hra_rent")

    def test_tax_uses_confirmed_lines_only(self):
        before = records_tax.run(self.db, "2026-27")
        self.assertEqual(before["statement"]["income"], {})
        categorise.confirm(self.db)
        after = records_tax.run(self.db, "2026-27")
        self.assertEqual(after["statement"]["income"]["salary"]["total"], 840_000)

    def test_recurring_and_mismatch(self):
        categorise.confirm(self.db)
        merchants = {r["merchant"] for r in categorise.recurring(self.db)}
        self.assertTrue({"netflix com", "spotify india", "airtel broadband"} <= merchants)
        result = records_tax.run(self.db, "2026-27")
        self.assertEqual([m["type"] for m in result["mismatches"]], ["interest"])  # SBI FD interest is missing
        self.assertIn("projected to 12", result["tax"]["salary_source"])
        # 60,000 TDS in 8 months -> 90,000 for the year; 98,430 - 90,000 = 8,430 < 10,000, so no advance tax
        self.assertEqual(result["tax"]["balance_due"], 8_430)
        self.assertFalse(any("Advance tax" in d["what"] for d in result["deadlines"]))

    def test_search(self):
        f, rows = communicate.search(self.db, "What did I pay the electrician in March?", date(2026, 12, 2))
        self.assertEqual([r["amount"] for r in rows], [-1800])

    def test_correction_confirms_line(self):
        categorise.correct(self.db, 1, "Bills")
        row = self.db.execute("SELECT category, status FROM txns WHERE id=1").fetchone()
        self.assertEqual(tuple(row), ("Bills", "confirmed"))


if __name__ == "__main__":
    unittest.main()
