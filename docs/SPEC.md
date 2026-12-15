# MoneyTrail v1 - Spec

Source: our deck, [MoneyTrail_PPT.pdf](MoneyTrail_PPT.pdf). This spec covers what version one builds.

## Problem Statement

A salaried person in India pays from several accounts, cards and UPI apps all year. They lose track of bills
and forgotten subscriptions. Once a year they have to rebuild the same data for income tax, often paying a CA
Rs 1,299+ or risking a Rs 5,000 late fee. Trackers (Fold, CRED) don't do tax; tax apps (ClearTax, TaxBuddy,
Quicko) only see the data at filing time.

## Solution

One ledger for every rupee, run by four agents with one job each. The user confirms what the agents suggest,
then gets alerts, can search any payment, and gets an income statement, a running tax estimate, AIS mismatches
and filing deadlines. MoneyTrail never pays, cancels, files, e-verifies or moves money.

## User Stories

1. As a salaried user, I want to upload a bank statement CSV, so that all my transactions are in one ledger.
2. As a user, I want to upload a PDF statement, so that I don't have to convert it myself (needs Claude).
3. As a user, I want unreadable lines shown to me instead of guessed, so that no wrong number enters my records.
4. As a user, I want re-uploading the same statement to add nothing, so that totals are never doubled.
5. As a user, I want every line linked to its file and row/page, so that I can check any figure against the statement.
6. As a user, I want my spending sorted into categories automatically, so that I can see where my money goes.
7. As a user, I want to confirm or correct each category, so that I stay in control of my records.
8. As a user, I want salary, interest, dividends, rent, insurance and investments tagged for tax, so that tax figures build themselves.
9. As a user, I want tax figures to use only lines I confirmed, so that a wrong suggestion never reaches my tax.
10. As a user, I want my bills and subscriptions found from repeating payments, so that I see what I pay every month.
11. As a user, I want a reminder a few days before each bill, so that I never pay late.
12. As a user, I want to see a yearly total for my subscriptions, so that I can cancel the ones I forgot.
13. As a user, I want to ask "What did I pay the electrician in March?", so that I can find any payment in seconds.
14. As a user, I want my AIS imported, so that I can see what the tax department already knows.
15. As a user, I want AIS entries that don't match my records flagged, so that I can give feedback before filing.
16. As a user, I want a running tax estimate under the new regime, so that I know what I owe during the year.
17. As a user, I want advance tax reminders with amounts when I owe Rs 10,000 or more, so that I avoid interest.
18. As a user, I want ITR and belated-return deadlines, so that I don't miss a filing date.
19. As a user, I want a review pack I can hand to my CA, so that their work is faster and cheaper.
20. As a user, I want to be told to see a CA when my case is outside version one, so that I don't trust a wrong number.
21. As a user, I want work to stop at the step that failed, so that half-finished results never move on.

## Implementation Decisions

- **Four modules, one per agent**, sharing one local SQLite ledger:
  1. **Intake** - CSV statements (common Indian bank column names, preamble lines skipped), PDF statements via Claude, AIS CSV. Only this agent reads documents.
  2. **Categorise** - whole-word keyword rules first; Claude only for lines no rule matches. Sets `suggested`; the user's `confirm`/`fix` sets `confirmed`. Finds recurring payments (3+ months, amount within 15%).
  3. **Records & Tax** - fixed code, no AI, no internet. New regime slabs for tax year 2026-27, Rs 75,000 standard deduction, no tax up to Rs 12 lakh taxable income (with marginal relief), 4% cess. Gross salary from AIS when present; mid-year salary is projected to 12 months.
  4. **Communicate** - alerts, search and the review pack. It only reads the ledger and Records & Tax output; Claude may turn a question into a search filter, but every amount shown comes from the ledger.
- **Ledger line states:** `new` -> `suggested` -> `confirmed`.
- **Claude is optional.** Model `claude-opus-5-5`, JSON-schema structured output, server-side refusal fallback. Without credentials every agent still works on rules (except PDF reading).
- **Interface:** a command line (`python -m moneytrail`). A web/phone UI comes later.

## Testing Decisions

- Test external behaviour only: what a command or agent returns for a given ledger.
- Records & Tax is tested against worked examples with known right answers (Rs 12.75 lakh salary = nil tax, marginal relief, slab examples).
- Intake, Categorise and Communicate are tested end to end on the fake sample statement and AIS in `sample_data/`.
- Tests run with Claude switched off so they are free and repeatable.

## Out of Scope (version one)

Account Aggregator connection; Form 16 PDF reading; old regime comparison; Form 124 and Form 121 generation;
belated/revised/updated return cost estimates; surcharge (income above Rs 50 lakh); business income, F&O,
crypto, foreign assets and GST (referred to a CA); push notifications; a web or phone app.

## Further Notes

- Real statements must never be committed: `sample_data/` holds fake data only, and `*.db` is git-ignored.
- Tax rules change every budget: only `records_tax.py` needs updating.
