# Milestone 1 – MoneyTrail v1

First working version of **MoneyTrail**, our AI-in-Finance agent project (Neel Maheshwari, Mansi Mehta, Aum Gandhi).

**Try it:** open `app/index.html` in a browser (or the team's shared Claude link) and click **Try the demo account**.

## What is in this milestone
- **Four agents, one job each**
  1. **Intake**: reads bank statement CSVs and AIS; unreadable lines are shown to the user, never guessed; duplicate statements are skipped.
  2. **Categorise**: sorts every payment automatically (rules, then AI for unknown payees) and learns from the user's corrections.
  3. **Records & Tax**: income statement, new vs old regime comparison (tax year 2026-27), TDS projected to the full year, advance-tax and ITR deadlines, AIS mismatch check. Fixed rules, no AI.
  4. **Assistant**: chat about your own money and tax, alerts (bills, subscriptions, regime savings, refunds, deadlines), step-by-step guides with official income-tax portal links.
- **Web app** (`app/`): sign-in with Claude account, demo account, sign out, Home / Transactions / Tax / Assistant / Accounts.
- **Python version** (`moneytrail/`) of the same agents with tests (`tests/`), run with `python -m unittest discover tests`.
- **Docs**: our deck (`docs/MoneyTrail_PPT.pdf`), the spec (`docs/SPEC.md`), a v1 screenshot (`docs/v1_demo.png`).

## Not in this milestone (next steps)
- Automatic bank linking through an Account Aggregator partner (needs an RBI-licensed partner).
- Reading PDF statements and Form 16; HRA and EPF in the old-regime comparison.
- Email/phone sign-in and real push notifications.
- Tax figures should be checked by a CA before anyone relies on them.

Sample data in this repo is made up.
