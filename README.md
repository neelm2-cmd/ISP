# ISP
AI IN FINANCE 
# Finance Agentic AI Project

An agentic AI project built with **Claude** in the **finance domain**. This repository documents our team setup, initial research across three candidate agent ideas, and ongoing development.

---

## Project docs

| Doc | What it covers |
|---|---|
| [Product](docs/PRODUCT.md) | Problem, users, what it does and never does, business model |
| [Design](docs/DESIGN.md) · [Wireframes](docs/wireframes/) | Principles, screens, wireframes, the Tax page, labels, the assistant's voice |
| [Architecture](docs/ARCHITECTURE.md) | Four agents, ledger, data flow, trust boundaries, main files |
| [Engineering](docs/ENGINEERING.md) | Run, test, coding rules, changing tax rules, known limits |
| [Planning](docs/PLANNING.md) | Done, next steps with dates, backlog, risks |
| [Unit economics](docs/UNIT-ECONOMICS.md) · [Excel](docs/MoneyTrail-unit-economics.xlsx) | Cost of each agent and gross margin on the ₹999 yearly plan, in India, from launch to scale |
| [Decisions (ADRs)](docs/adr/README.md) | Ten decisions: why, what, and what they cost |
| [Spec](docs/SPEC.md) · [Grilling](docs/GRILLING.md) · [Roast Room](docs/roast-room/verdict.md) | Earlier work |

## Team Members
* **Neel Maheshwari**
* **Mansi Mehta**
* **Aum Gandhi**

---

## Candidate Agent Ideas (Under Evaluation)

We are currently researching three finance-focused agent concepts. Our final project will be locked at the end of Session 2.

| # | Agent Idea | Core Purpose | Key Data & Tools |
| :--- | :--- | :--- | :--- |
| **1** | **Gold Investment & Purchase Advisory** | Compares physical gold (24K/22K/18K), Gold ETFs, and digital gold by factoring in live rates, making charges, GST, and macro trends to guide buy/hold decisions. | Live gold price APIs (XAU/INR & city-wise rates), Python for cost & tax calculations |
| **2** | **Crypto Agent Trader** | Monitors crypto pairs 24/7, evaluates technical indicators and sentiment against strict risk rules, executes simulated paper trades, and logs a rationale for every trade. | Alpaca Paper Trading API, Python for indicators & hard-coded risk guardrails |
| **3** | **Personal Financial Activity Hub (MoneyTrail)** | Consolidates bank, UPI, and card statements to auto-categorize spending, find any transaction, flag upcoming bills and forgotten subscriptions, keep every record, build a yearly income statement, and guide the user through income-tax filings (advance tax, AIS check, ITR, e-verification). | Claude PDF/CSV parsing, Account Aggregator data (with consent), Python + local SQLite ledger for deterministic tax math |

---

### Detailed Concept Breakdown

#### 1. Gold Investment & Purchase Advisory
* **Problem:** Retail buyers and investors face fragmented pricing across physical jewelry, bullion, Gold ETFs, and digital gold, along with hidden making charges, GST, and timing uncertainty.
* **Agent Workflow:** Pulls live gold rates, calculates total landed cost across formats, evaluates key drivers (USD/INR, inflation, seasonal demand), and recommends an optimal purchase or SIP strategy based on user budget and horizon.

#### 2. Crypto Agent Trader (Paper Trading)
* **Problem:** Crypto markets operate 24/7 with high volatility, making manual tracking difficult and prone to emotional trading errors.
* **Agent Workflow:** Fetches live market data, checks predefined technical and risk rules, places simulated buy/sell orders via a paper-trading API, and maintains a structured trade journal explaining each action.

#### 3. Personal Financial Activity Hub (MoneyTrail)
* **Problem:** Managing multiple bank accounts, UPI transactions, credit cards, and investments makes it hard to get a unified view of monthly cash flow and spending habits. Once a year, the same data has to be rebuilt for income tax, often with a paid CA.
* **What it does:** One view of every account; search any transaction; alerts for upcoming bills and forgotten subscriptions; all records kept; a yearly income statement; and a tax filing guide with a running tax estimate and deadline reminders.
* **Tax filings it guides (salaried, ITR-1/ITR-2):** Form 124 (was 12BB) to the employer, Form 121 (was 15G/15H), advance tax, AIS check and feedback, ITR filing and e-verification, and belated, revised or updated returns. Business income, F&O, crypto, foreign assets and GST are referred to a CA.
* **Agent Workflow:** Four agents, one job each:
  1. **Intake:** reads statements, receipts, Form 16 and AIS into one ledger.
  2. **Categorise:** sorts spending, finds bills and subscriptions, tags tax items.
  3. **Records & Tax:** builds the income statement, tax estimate (coded rules, not the LLM) and filing deadlines.
  4. **Communicate:** sends alerts, answers questions and prepares review packs.
* **Human control:** The user confirms categories and AIS mismatches. Agents never pay bills, cancel subscriptions, file, e-verify, pay tax or move money, and never hold portal passwords or OTPs.

---

## Planned Tech Stack
* **AI Model:** Claude Pro / Claude API (with MCP tool integrations)
* **Logic & Calculations:** Python (for deterministic financial math and risk limits)
* **Version Control:** Git & GitHub

---

## Project Roadmap
- [x] Form project group (3 members)
- [x] Activate Claude Pro subscription
- [x] Initialize GitHub repository & add `README.md`
- [x] Research 3 finance-domain agent ideas
- [x] Lock final agent concept: **MoneyTrail** ([deck](docs/MoneyTrail_PPT.pdf), [spec](docs/SPEC.md))
- [x] Build v1 of the four agents (CLI, sample data, tests)
- [ ] Integrate live data (Account Aggregator, Form 16)
- [ ] Test, evaluate, and prepare final demo

---

## MoneyTrail v1: run it

**No coding needed:** open `app/index.html` in any browser (or the shared Claude link). Click *Load sample data*, or upload your bank statement CSV and AIS CSV. Everything runs in the browser.

### Google sign-in on Vercel

The deployed web app uses Google's official Sign in with Google button and verifies the returned ID token on the server. To enable it, create a Web OAuth client in Google Cloud, add the deployed site and local development URL as authorized JavaScript origins, then set `GOOGLE_CLIENT_ID` in the Vercel project environment and redeploy. The Google client ID is public; do not put a client secret in the browser. Google sign-in identifies the user, while their MoneyTrail data remains stored in that browser on that device; cloud sync and cross-device recovery are not enabled.

For developers, the same four agents also run in Python:

Four agents, one job each, sharing one local ledger (`moneytrail.db`):

| Agent | Code | Job |
| :--- | :--- | :--- |
| 1 · Intake | `moneytrail/intake.py` | Reads statements (CSV, or PDF with Claude) and AIS into the ledger; unclear lines go to you |
| 2 · Categorise | `moneytrail/categorise.py` | Suggests categories and tax tags, finds bills and subscriptions |
| 3 · Records & Tax | `moneytrail/records_tax.py` | Income statement, new-regime tax estimate, AIS mismatches, deadlines. Fixed code, no AI |
| 4 · Communicate | `moneytrail/communicate.py` | Alerts, search ("What did I pay the electrician in March?"), review pack. Cannot change any number |

Needs Python 3.10+. Works with no API key (rules only). For Claude features: `pip install -r requirements.txt`, then `ant auth login` and `export MONEYTRAIL_AI=1`, or set `ANTHROPIC_API_KEY`.

```bash
python -m moneytrail import sample_data/hdfc_savings_sample.csv --account "HDFC savings"
python -m moneytrail import-ais sample_data/ais_sample.csv
python -m moneytrail categorise
python -m moneytrail review          # check the suggestions
python -m moneytrail confirm         # or: fix <id> <Category> --tag <tax_tag>
python -m moneytrail recurring
python -m moneytrail tax
python -m moneytrail items           # tax items: source, possible treatment, why, and whether you must check it
python -m moneytrail filing --answers capital_gains=no,business_income=no,foreign_assets_or_income=no,fno_or_crypto=no,other_income=no
python -m moneytrail --today 2026-12-02 alerts
python -m moneytrail ask "What did I pay the electrician in March?"
python -m moneytrail pack --out review_pack.md
python -m unittest discover tests
```

Sample data is fake. Never commit real statements.


## Filing guidance: what is and isn't verified

`moneytrail/filing_guide.py` suggests an ITR form only when the guide for that tax year has `verified_on` set.
Today no year is verified: the official pages could not be opened from the build session, and the
Income Tax Department says the forms for tax year 2026-27 (Income-tax Act, 2025) are not notified yet.
To switch a year on, open its `official_url`, check every rule in `VERIFIED_GUIDES` (also in `app/index.html`)
against the page, fix any that differ, and set `verified_on` to that date. Until then MoneyTrail gives a
document checklist, checks before submitting and the official portal link, but no form.

## How the tax estimate is kept honest

* **Demo data is labelled.** In the demo account every tax figure says "Illustrative estimate — demo data".
* **Gross salary and TDS** come only from Form 16 (typed in by you on the Tax page) or AIS, with the source and date shown.
  Bank credits are take-home pay, so they are never used for gross salary. If salary, TDS or the tax year is missing,
  the page says "Calculation needs review" and shows no balance.
* **Every step is shown:** slabs, rebate (₹0 above ₹12 lakh taxable), marginal relief, 4% cess and rounding.
* **AIS vs your statements:** a difference (for example AIS interest ₹6,800 vs ₹4,760 in statements) is shown with
  both results, and nothing is counted twice. You say which is right.
* **Every balance is an estimate.** Advance tax wording follows the ₹10,000 rule, never as a guarantee.
* **No exact due date or ITR form for tax year 2026-27** until they are announced: the return is expected in July 2027.
* **Prepare my filing** gathers documents, open questions and a review summary, then opens the official portal in a new tab.
  You submit, e-verify and pay yourself. MoneyTrail never asks for passwords, OTPs, UPI PINs or card details.

## Use MoneyTrail's agents from Claude (MCP)

Session 6 (Tools and MCP): `moneytrail/mcp_server.py` turns the agents into tools that Claude can call.
Claude only writes the request; this code reads the ledger and does the sums.

| Tool | What it gives back |
|---|---|
| `tax_estimate` | Every calculation step, where salary came from, AIS mismatches, dates. No balance when inputs need review |
| `tax_items` | Lines that may matter for tax, with source, reason and status |
| `find_transactions` | Lines matching a plain question, with their source file and row |
| `alerts` | Bills due, missing months, AIS mismatches |
| `filing_checklist` | Questions, documents, checks before submitting, official portal |

All five only **read**. None imports, files, e-verifies or pays. Two gates are in code: a wrong tax year (2026-29) is refused,
and when salary or TDS is missing no balance is given.

Set up once (Mac/Linux; on Windows the Python is `.venv\Scripts\python` and you edit `.mcp.json` to match):

```bash
python3 -m venv .venv && .venv/bin/pip install fastmcp
```

`.mcp.json` plugs it into Claude Code for this folder, and `.claude/settings.json` allows the five read-only tools.
Approve `moneytrail` the first time Claude Code asks, then start a new session and ask: "Use the moneytrail tools: how much tax do I owe?"
Test a tool without AI: `.venv/bin/fastmcp call moneytrail/mcp_server.py tax_estimate tax_year=2026-27`.
