"""MoneyTrail command line.  Run `python -m moneytrail --help`."""
import argparse
import json
import sys
from datetime import date

from . import categorise as cat_agent
from . import communicate, filing_guide, intake, records_tax
from .ledger import connect, fy_of


def show(title, items):
    print(f"\n== {title}")
    for i in items:
        print("  " + i)
    if not items:
        print("  (none)")


def step(name, fn, *a):
    """Run one agent. If it fails, work stops here and the user is told which step is waiting."""
    try:
        return fn(*a)
    except Exception as e:
        sys.exit(f"\nStopped at step '{name}': {e}\nNothing after this step was run. Fix the problem and run again.")


def main(argv=None):
    p = argparse.ArgumentParser(prog="moneytrail", description="Your money, bills and tax in one ledger.")
    p.add_argument("--db", default="moneytrail.db")
    p.add_argument("--today", type=date.fromisoformat, default=date.today(), help="YYYY-MM-DD (for demos)")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("import", help="Intake: add a bank/card statement (CSV, or PDF with Claude)")
    s.add_argument("file"); s.add_argument("--account", required=True)
    s = sub.add_parser("import-ais", help="Intake: add your AIS (CSV)"); s.add_argument("file")
    sub.add_parser("categorise", help="Categorise: suggest categories and tax tags")
    sub.add_parser("review", help="List lines waiting for your confirmation")
    s = sub.add_parser("confirm", help="Confirm suggested lines (all, or given ids)"); s.add_argument("ids", nargs="*", type=int)
    s = sub.add_parser("fix", help="Correct one line's category")
    s.add_argument("id", type=int); s.add_argument("category"); s.add_argument("--tag")
    sub.add_parser("recurring", help="Bills and subscriptions found")
    s = sub.add_parser("tax", help="Records & Tax: income statement and tax estimate"); s.add_argument("--fy")
    s = sub.add_parser("items", help="Records & Tax: tax items found, with source, reason and status"); s.add_argument("--fy")
    s = sub.add_parser("filing", help="Records & Tax: which return may fit, checklist and official link")
    s.add_argument("--fy"); s.add_argument("--answers", default="", help="e.g. capital_gains=no,business_income=no,house_properties=1")
    sub.add_parser("alerts", help="Communicate: what needs your attention")
    s = sub.add_parser("ask", help="Communicate: find transactions"); s.add_argument("question")
    s = sub.add_parser("pack", help="Communicate: write a review pack for you or your CA")
    s.add_argument("--fy"); s.add_argument("--out", default="review_pack.md")
    a = p.parse_args(argv)

    db = connect(a.db)
    fy = getattr(a, "fy", None) or fy_of(a.today.isoformat())

    if a.cmd == "import":
        r = step("1 Intake", intake.import_statement, db, a.file, a.account)
        print(f"Added {r['added']} lines, {r['skipped_duplicates']} already saved, {len(r['unclear'])} need you"
              + (f", covers {r['from']} to {r['to']}." if r["from"] else "."))
        show("Lines I could not read - please check these yourself", [f"{u['source_ref']}: {u['raw']}" for u in r["unclear"]])
    elif a.cmd == "import-ais":
        r = step("1 Intake", intake.import_ais, db, a.file)
        print(f"Added {r['added']} AIS entries.")
        show("AIS rows I could not read", [f"{u['source_ref']}: {u['raw']}" for u in r["unclear"]])
    elif a.cmd == "categorise":
        r = step("2 Categorise", cat_agent.categorise, db)
        print(f"Suggested {r['suggested']} categories ({r['by_rules']} by rules, {r['by_claude']} by Claude). "
              f"Run `review`, then `confirm` or `fix`.")
    elif a.cmd == "review":
        rows = db.execute("SELECT * FROM txns WHERE status='suggested' ORDER BY date").fetchall()
        show("Waiting for you", [f"#{r['id']:<4} {r['date']} {r['amount']:>11,.2f}  {r['category']:<13} {r['tax_tag'] or '':<26} {r['description'][:50]}" for r in rows])
    elif a.cmd == "confirm":
        print(f"Confirmed {cat_agent.confirm(db, a.ids)} lines.")
    elif a.cmd == "fix":
        print("Corrected." if cat_agent.correct(db, a.id, a.category, a.tag) else "No such line.")
    elif a.cmd == "recurring":
        show("Bills and subscriptions", [f"{r['merchant']:<20} Rs {r['amount']:>9,.0f} every ~{r['every_days']:.0f} days, next ~{r['next_due']} ({r['category']}; {r['source']})" for r in cat_agent.recurring(db)])
    elif a.cmd == "tax":
        r = step("3 Records & Tax", records_tax.run, db, fy)
        print(json.dumps({k: r[k] for k in ("tax", "mismatches", "deadlines", "refer_to_ca")}, indent=2))
        show("Income (confirmed lines)", [f"{k}: Rs {v['total']:,.2f}" for k, v in r["statement"]["income"].items()])
        if r["statement"]["unconfirmed_lines"]:
            print(f"\nNote: {r['statement']['unconfirmed_lines']} unconfirmed lines are left out.")
    elif a.cmd == "items":
        r = step("3 Records & Tax", records_tax.run, db, fy)
        label = {"confirmed": "CONFIRMED", "suggested": "suggested", "needs_review": "CHECK"}
        show("Tax items (a bank line is a hint, not proof: CHECK items need you)",
             [f"{label[i['status']]:<9} {i['treatment']:<40} Rs {i['amount']:>11,.2f}  {i['description'][:35]}  [{i['source']}]\n            {i['why']}"
              for i in r["items"]])
    elif a.cmd == "filing":
        r = step("3 Records & Tax", records_tax.run, db, fy)
        profile = {"tax_year": fy}
        for pair in filter(None, a.answers.split(",")):
            k, _, v = pair.partition("=")
            v = v.strip().lower()
            profile[k.strip()] = True if v in ("yes", "y", "true") else False if v in ("no", "n", "false") else float(v)
        rv = filing_guide.build_filing_review(r, profile)
        print(f"Status: {rv['status']}\n{rv['message']}")
        if rv.get("note"):
            print(rv["note"])
        if rv["status"] == "guided_review":
            print(f"Possible form: {rv['possible_route']} - {rv['why']}\nOfficial page: {rv['official_link']} (checked {rv['source_checked_on']})")
            show("Steps", [f"{n}. {s}" for n, s in enumerate(rv["steps"], 1)])
        show("Questions for you (answer with --answers key=yes/no)", rv["questions_for_user"])
        show("Documents to keep ready", rv["documents"])
        show("Check before you submit", rv["before_you_submit"])
        print(f"\nOfficial portal: {rv['official_portal']} - you file, e-verify and pay there yourself.")
    elif a.cmd == "alerts":
        r = step("3 Records & Tax", records_tax.run, db, fy)
        show(f"Alerts for {a.today}", step("4 Communicate", communicate.alerts, db, a.today, r))
    elif a.cmd == "ask":
        f, rows = step("4 Communicate", communicate.search, db, a.question, a.today)
        print(f"Searched for: {f}")
        show(f"{len(rows)} matching transactions", [f"{r['date']} Rs {r['amount']:>11,.2f}  {r['description'][:55]}  [{r['source_file']} {r['source_ref']}]" for r in rows])
        if rows:
            print(f"  Total: Rs {sum(r['amount'] for r in rows):,.2f}")
    elif a.cmd == "pack":
        r = step("3 Records & Tax", records_tax.run, db, fy)
        print("Wrote", step("4 Communicate", communicate.review_pack, r, a.out))


if __name__ == "__main__":
    main()
