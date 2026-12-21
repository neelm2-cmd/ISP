"""Build MoneyTrail's fixed, replayable FY 2026-27 demonstration data."""
import csv
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "sample_data"


def build():
    rows = []
    balance = 100_000.00
    for month in range(4, 13):
        year = 2026
        rows.extend([
            (date(year, month, 1), "SALARY CREDIT ACME TECHNOLOGIES PVT LTD", 0, 135_000),
            (date(year, month, 3), "UPI RENT RAJESH SHAH", 30_000, 0),
            (date(year, month, 5), "UPI DMART GROCERY", 5_200 + month * 83, 0),
            (date(year, month, 7), "UPI SWIGGY FOOD", 690 + month * 19, 0),
            (date(year, month, 12), "UPI UBER INDIA", 380 + month * 23, 0),
            (date(year, month, 15), "BILLDESK TORRENT POWER ELECTRICITY", 1_450 + month * 27, 0),
            (date(year, month, 18), "ACH NETFLIX COM SUBSCRIPTION", 649, 0),
            (date(year, month, 21), "UPI APOLLO PHARMACY", 540 + month * 17, 0),
            (date(year, month, 23), "UPI ZOMATO FOOD", 510 + month * 13, 0),
        ])
        if month in (6, 9, 12):
            rows.append((date(year, month, 26), "UPI INDIAN RAILWAYS TRAVEL", 2_400 + month * 75, 0))
        if month in (6, 9, 12):
            rows.append((date(year, month, 28), "INTEREST CREDIT SAVINGS", 0, 1_200))
    for month in range(1, 4):
        year = 2027
        rows.extend([
            (date(year, month, 1), "SALARY CREDIT ACME TECHNOLOGIES PVT LTD", 0, 135_000),
            (date(year, month, 3), "UPI RENT RAJESH SHAH", 30_000, 0),
            (date(year, month, 5), "UPI DMART GROCERY", 5_200 + month * 83, 0),
            (date(year, month, 7), "UPI SWIGGY FOOD", 690 + month * 19, 0),
            (date(year, month, 12), "UPI UBER INDIA", 380 + month * 23, 0),
            (date(year, month, 15), "BILLDESK TORRENT POWER ELECTRICITY", 1_450 + month * 27, 0),
            (date(year, month, 18), "ACH NETFLIX COM SUBSCRIPTION", 649, 0),
            (date(year, month, 21), "UPI APOLLO PHARMACY", 540 + month * 17, 0),
            (date(year, month, 23), "UPI ZOMATO FOOD", 510 + month * 13, 0),
        ])
        if month == 3:
            rows += [(date(year, month, 18), "UPI RAMESH ELECTRICIAN HOME REPAIR", 1_800, 0),
                     (date(year, month, 26), "UPI INDIAN RAILWAYS TRAVEL", 2_625, 0),
                     (date(year, month, 28), "INTEREST CREDIT SAVINGS", 0, 1_200)]
    rows.append((date(2026, 10, 10), "AMAZON REFUND SMALL APPLIANCE", 0, 1_799))
    # possible tax savings the guided replay points out (80C life insurance and PPF, 80D health insurance)
    rows += [(date(2026, 7, 10), "LIC PREMIUM POLICY 88410", 24_000, 0),
             (date(2026, 11, 5), "STAR HEALTH INSURANCE PREMIUM", 18_500, 0),
             (date(2027, 1, 15), "PPF DEPOSIT SBI", 50_000, 0)]
    # Shopping budget walkthrough: both April and May exceed a ₹5,000 monthly limit.
    rows += [(date(2026, 4, 10), "AMAZON SHOPPING HOME STORAGE", 3_200, 0),
             (date(2026, 4, 20), "FLIPKART SHOPPING HEADPHONES", 2_600, 0),
             (date(2026, 5, 10), "AMAZON SHOPPING KITCHENWARE", 2_900, 0),
             (date(2026, 5, 20), "MYNTRA SHOPPING CLOTHING", 2_800, 0)]
    rows.sort(key=lambda r: (r[0], r[1]))

    statement = OUT / "simulated_year.csv"
    with statement.open("w", encoding="utf-8", newline="") as f:
        f.write("# MoneyTrail fictional bank demonstration data; INR; FY 2026-27\n")
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["Date", "Narration", "Withdrawal", "Deposit", "Closing Balance"])
        for d, desc, debit, credit in rows:
            balance = round(balance - debit + credit, 2)
            w.writerow([d.isoformat(), desc, f"{debit:.2f}" if debit else "", f"{credit:.2f}" if credit else "", f"{balance:.2f}"])
        w.writerow(["SMUDGED DATE", "UNREADABLE LINE — REVIEW REQUIRED", "", "", ""])

    ais_rows = []
    for month in range(4, 13):
        ais_rows += [(date(2026, month, 30 if month != 6 else 30), "Salary", "Acme Technologies Pvt Ltd (Form 24Q)", 150_000),
                     (date(2026, month, 30 if month != 6 else 30), "TDS", "Acme Technologies Pvt Ltd", 15_000)]
    for month in range(1, 4):
        ais_rows += [(date(2027, month, 30 if month != 2 else 28), "Salary", "Acme Technologies Pvt Ltd (Form 24Q)", 150_000),
                     (date(2027, month, 30 if month != 2 else 28), "TDS", "Acme Technologies Pvt Ltd", 15_000)]
    for month in (6, 9, 12):
        ais_rows.append((date(2026, month, 28), "Interest from savings bank", "Sampurna Cooperative Bank", 1_200))
    ais_rows.append((date(2027, 3, 28), "Interest from savings bank", "Sampurna Cooperative Bank", 1_200))
    with (OUT / "simulated_ais.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["Date", "Information Category", "Source", "Amount"])
        for d, typ, src, amount in ais_rows:
            w.writerow([d.isoformat(), typ, src, amount])
    return len(rows)


if __name__ == "__main__":
    print(f"Generated {build()} statement rows and annual AIS data.")
