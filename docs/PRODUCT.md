# Product: MoneyTrail

Team: Neel Maheshwari, Mansi Mehta, Aum Gandhi · Course: AI in Finance (ISP 2026)
Related: [Design](DESIGN.md) · [Architecture](ARCHITECTURE.md) · [Engineering](ENGINEERING.md) · [Planning](PLANNING.md) · [Decisions](adr/README.md) · [Spec](SPEC.md)

## One line

One place for every rupee a salaried Indian earns and spends, which also prepares the person's income tax all year, so filing in July is a check, not a scramble.

## The problem

- A salaried person pays from several bank accounts, cards and UPI apps. Bills and forgotten subscriptions slip.
- Once a year the same data is rebuilt for income tax, often by paying a CA ₹1,299 or more, or by risking a ₹5,000 late fee.
- Trackers (Fold, CRED) do not do tax. Tax apps (ClearTax, TaxBuddy, Quicko) only see the data at filing time.

## Who it is for

| | Version one |
|---|---|
| Main user | Salaried person in India, 1 to 3 bank accounts, files their own return or uses a CA |
| Banks read | HDFC, SBI, ICICI, Axis (CSV) |
| Not for (sent to a CA) | Business income, F&O, crypto, foreign assets, income above ₹50 lakh, GST |

## What it does

| Job | Agent | What the user sees |
|---|---|---|
| Bring the data in | 1 Intake | Link a bank through Account Aggregator (UPI payments come with it; live once a licensed partner is in place, demo works now) or upload a statement or AIS. A receipt: "135 new, 0 already saved, 1 needs you, covers 1 Apr to 30 Nov". Missing months are flagged |
| Sort it | 2 Categorise | Every payment in a category, tax items tagged, bills and subscriptions found. The user confirms or corrects |
| Stay within budget | 2 Categorise + 4 Assistant | Monthly limit per category (for example Food ₹5,000). Warning at 80%, alert and pop-up when crossed. Email/SMS later ([MCP options](MCP-OPTIONS.md)) |
| Do the tax maths | 3 Records & Tax | Income statement and a tax estimate with every step and source, AIS mismatches with both results, dates |
| Talk to the user | 4 Assistant | Alerts, answers ("What did I pay the electrician in March?"), step-by-step guides, "Prepare my filing" and a review summary. Reads every agent's data, offers one-click buttons for settings ("Set Food limit to ₹5,000"), and searches the web for public facts with sources |

## What it never does

- Never pays, cancels, files, e-verifies or moves money.
- Never asks for or stores bank or portal passwords, OTPs, UPI PINs or card details.
- Never guesses an unreadable line or a missing salary figure. It shows it and asks.
- Never calls an estimate a final amount, and never names a return form or an exact due date before the official rules are out.

## How we know it works (version one)

- 100% of readable statement lines with the right date and amount; every unreadable line flagged; zero duplicates.
- Tax estimate matches worked examples (for example ₹12.75 lakh salary means nil tax; the demo gives ₹98,430 total tax).
- Every figure on the tax page shows its source.

## Business model

Decided in the Roast Room ([verdict](roast-room/verdict.md), [ADR 0008](adr/0008-free-tracker-paid-tax-pack.md)): the tracker is free all year; the tax review pack is paid at filing time (test ₹999 against ₹499), with CA-assisted filing as the upsell.

## Out of scope for version one

Live Account Aggregator linking (the flow is built; it needs a licensed partner), reading Form 16 PDFs, credit-card statements, push notifications,
surcharge, business income, and anything that files or pays.
