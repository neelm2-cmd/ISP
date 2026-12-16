"""Run: python -m unittest discover tests   (no API key needed; Claude is switched off)."""
import os
import unittest
from datetime import date
from pathlib import Path

os.environ["MONEYTRAIL_AI"] = "0"

from moneytrail import categorise, communicate, filing_guide, intake, records_tax
from moneytrail.ledger import connect, fy_of

SAMPLE = Path(__file__).resolve().parent.parent / "sample_data"


class TaxRules(unittest.TestCase):
    """Records & Tax against worked examples (new regime, tax year 2026-27)."""

    def total(self, salary, other=0):
        return records_tax.tax_new_regime(salary, other)["total_tax"]

    def test_zero_tax_up_to_12_lakh_taxable(self):
        self.assertEqual(self.total(1_275_000), 0)  # 12.75L salary - 75k standard deduction = 12L

    def test_rebate_and_relief_are_explicit(self):
        r = records_tax.tax_new_regime(1_275_000, 0)  # taxable 12,00,000
        self.assertEqual((r["rebate"], r["marginal_relief"], r["total_tax"]), (60_000, 0, 0))
        r = records_tax.tax_new_regime(1_285_000, 0)  # taxable 12,10,000: slab 61,500, relief caps it at 10,000
        self.assertEqual((r["rebate"], r["marginal_relief"], r["after_rebate"]), (0, 51_500, 10_000))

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
        self.assertEqual(result["tax"]["rebate"], 0)  # taxable 14,30,960 is above 12 lakh
        self.assertEqual(result["tax"]["status"], "estimate")
        filing = [d for d in result["deadlines"] if d["date"] is None]
        self.assertEqual(filing[0]["when"], "July 2027 (expected)")  # no exact date until it is announced
        # If the AIS interest gap of 2,040 is the user's, tax is computed on AIS interest instead (not added twice)
        with_ais = records_tax.tax_new_regime(1_500_000, 6_800 + 1_200)
        self.assertEqual(with_ais["total_tax"] - 90_000, 8_748)

    def test_no_ais_means_needs_review_not_bank_credits(self):
        categorise.confirm(self.db)
        self.db.execute("DELETE FROM ais")
        result = records_tax.run(self.db, "2026-27")
        self.assertEqual(result["tax"]["status"], "needs_review")
        self.assertEqual(result["tax"]["gross_salary"], 0)

    def test_search(self):
        f, rows = communicate.search(self.db, "What did I pay the electrician in March?", date(2026, 12, 2))
        self.assertEqual([r["amount"] for r in rows], [-1800])

    def test_correction_confirms_line(self):
        categorise.correct(self.db, 1, "Bills")
        row = self.db.execute("SELECT category, status FROM txns WHERE id=1").fetchone()
        self.assertEqual(tuple(row), ("Bills", "confirmed"))


if __name__ == "__main__":
    unittest.main()


class Agent3Suggestions(unittest.TestCase):
    def setUp(self):
        self.db = connect(":memory:")
        intake.import_statement(self.db, str(SAMPLE / "hdfc_savings_sample.csv"), "HDFC")
        intake.import_ais(self.db, str(SAMPLE / "ais_sample.csv"))
        categorise.categorise(self.db)

    def test_items_have_source_reason_and_status(self):
        items = records_tax.tax_items(self.db, "2026-27")
        for i in items:
            self.assertTrue(i["source"] and i["treatment"] and i["why"])
            self.assertIn(i["status"], ("confirmed", "suggested", "needs_review"))
        # a bank payment never proves a deduction
        self.assertTrue(all(i["status"] == "needs_review" for i in items if "old regime" in i["treatment"]))
        # card bill payments and spending are not tax items
        self.assertFalse(any("CREDIT CARD" in i["description"].upper() for i in items))

    def test_unknown_credit_needs_review_and_refund_is_not_income(self):
        self.db.execute("INSERT INTO txns (account,date,description,amount,source_file,source_ref,category,status) "
                        "VALUES ('HDFC','2026-06-02','IMPS FROM RAHUL',25000,'x.csv','row 1','Other','suggested'),"
                        "('HDFC','2026-06-03','AMAZON REFUND',1999,'x.csv','row 2','Shopping','suggested')")
        items = {i["description"]: i for i in records_tax.tax_items(self.db, "2026-27")}
        self.assertEqual(items["IMPS FROM RAHUL"]["status"], "needs_review")
        self.assertEqual(items["AMAZON REFUND"]["treatment"], "Refund, not income")

    def test_confirmed_deduction_stays_confirmed(self):
        tid = self.db.execute("SELECT id FROM txns WHERE tax_tag='deduction:80d_health'").fetchone()[0]
        categorise.confirm(self.db, [tid])
        item = next(i for i in records_tax.tax_items(self.db, "2026-27") if i["id"] == tid)
        self.assertEqual(item["status"], "confirmed")


class FilingGuide(unittest.TestCase):
    BASE = {"capital_gains": False, "business_income": False, "foreign_assets_or_income": False,
            "fno_or_crypto": False, "other_income": False}

    def setUp(self):
        db = connect(":memory:")
        intake.import_statement(db, str(SAMPLE / "hdfc_savings_sample.csv"), "HDFC")
        intake.import_ais(db, str(SAMPLE / "ais_sample.csv"))
        categorise.categorise(db)
        categorise.confirm(db)
        self.r = records_tax.run(db, "2026-27")

    def test_asks_before_guiding(self):
        rv = filing_guide.build_filing_review(self.r, {"tax_year": "2026-27"})
        self.assertEqual(rv["status"], "need_user_answers")
        self.assertEqual(len(rv["questions_for_user"]), 5)

    def test_unsupported_goes_to_professional(self):
        rv = filing_guide.build_filing_review(self.r, {**self.BASE, "tax_year": "2026-27", "fno_or_crypto": True})
        self.assertEqual(rv["status"], "professional_review")
        self.assertNotIn("possible_route", rv)

    def test_no_form_without_verified_guide(self):
        rv = filing_guide.build_filing_review(self.r, {**self.BASE, "tax_year": "2026-27"})
        self.assertEqual(rv["status"], "guide_needs_verification")
        self.assertNotIn("possible_route", rv)
        self.assertTrue(rv["documents"] and rv["before_you_submit"] and rv["official_portal"].startswith("https://"))

    def test_route_from_verified_guide(self):
        guides = {"2026-27": {"verified_on": "2027-01-01", "official_url": "https://example.gov.in/itr",
                              "itr1": {"max_total_income": 5_000_000, "max_ltcg_112a": 125_000, "max_agri_income": 5_000, "max_house_properties": 2}}}
        p = {**self.BASE, "tax_year": "2026-27"}
        self.assertEqual(filing_guide.build_filing_review(self.r, p, guides)["status"], "need_user_answers")  # asks route questions
        p.update(resident=True, director_or_unlisted_shares=False, house_properties=1, agri_income=0)
        rv = filing_guide.build_filing_review(self.r, p, guides)
        self.assertEqual((rv["status"], rv["possible_route"]), ("guided_review", "ITR-1"))
        p.update(capital_gains=True, ltcg_112a=0, other_capital_gains=True)
        self.assertEqual(filing_guide.build_filing_review(self.r, p, guides)["possible_route"], "ITR-2")


class McpServer(unittest.TestCase):
    """The MCP tools answer from the ledger and refuse bad input (needs fastmcp)."""

    def test_tools_and_gates(self):
        try:
            import asyncio
            from fastmcp import Client
            from moneytrail import mcp_server
        except ImportError:
            self.skipTest("fastmcp not installed")
        import tempfile
        path = os.path.join(tempfile.mkdtemp(), "t.db")
        db = connect(path)
        intake.import_statement(db, str(SAMPLE / "hdfc_savings_sample.csv"), "HDFC")
        intake.import_ais(db, str(SAMPLE / "ais_sample.csv"))
        categorise.categorise(db)
        categorise.confirm(db)
        db.close()
        os.environ["MONEYTRAIL_DB"] = path

        async def go():
            async with Client(mcp_server.mcp) as c:
                r = await c.call_tool("tax_estimate", {"tax_year": "2026-27"})
                self.assertEqual(r.data["tax"]["balance_due"], 8_430)
                with self.assertRaises(Exception):
                    await c.call_tool("tax_estimate", {"tax_year": "2026-29"})
        asyncio.run(go())
