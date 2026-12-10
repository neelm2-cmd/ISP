# ISP
AI IN FINANCE 
# Finance Agentic AI Project

An agentic AI project built with **Claude** in the **finance domain**. This repository documents our team setup, initial research across three candidate agent ideas, and ongoing development.

---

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
| **3** | **Personal Financial Activity Hub** | Consolidates bank, UPI, and card statements to auto-categorize spending, flag recurring leaks/subscriptions, track budgets, and answer natural-language cash flow queries. | Claude PDF/CSV parsing, Python + local SQLite ledger for deterministic math |

---

### Detailed Concept Breakdown

#### 1. Gold Investment & Purchase Advisory
* **Problem:** Retail buyers and investors face fragmented pricing across physical jewelry, bullion, Gold ETFs, and digital gold, along with hidden making charges, GST, and timing uncertainty.
* **Agent Workflow:** Pulls live gold rates, calculates total landed cost across formats, evaluates key drivers (USD/INR, inflation, seasonal demand), and recommends an optimal purchase or SIP strategy based on user budget and horizon.

#### 2. Crypto Agent Trader (Paper Trading)
* **Problem:** Crypto markets operate 24/7 with high volatility, making manual tracking difficult and prone to emotional trading errors.
* **Agent Workflow:** Fetches live market data, checks predefined technical and risk rules, places simulated buy/sell orders via a paper-trading API, and maintains a structured trade journal explaining each action.

#### 3. Personal Financial Activity Hub
* **Problem:** Managing multiple bank accounts, UPI transactions, credit cards, and investments makes it hard to get a unified view of monthly cash flow and spending habits.
* **Agent Workflow:** Ingests exported statements (CSV/PDF), categorizes transactions, identifies unusual charges or unused subscriptions, tracks savings goals, and provides interactive financial summaries.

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
- [ ] Lock final agent concept (End of Session 2)
- [ ] Build MVP & integrate live data/tools
- [ ] Test, evaluate, and prepare final demo
- [ ] 
