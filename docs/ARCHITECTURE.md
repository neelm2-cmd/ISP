# Architecture: MoneyTrail

How the parts fit together. Why each choice was made is in the [decisions (ADRs)](adr/README.md).

## Big picture

Four agents with one job each ([ADR 0001](adr/0001-four-agents-one-job-each.md)) share one ledger. The same design exists twice:

| | Web app | Python version |
|---|---|---|
| Where | `app/index.html`, one file, runs as a Claude artifact | `moneytrail/` package |
| Who uses it | End users, the demo | The team, tests, Claude Code |
| Storage | Per-user store in the artifact (or the browser for the demo) | Local SQLite file `moneytrail.db` |
| AI | Claude through the artifact (no API key in the page) | Optional Anthropic API |
| Way in | Browser | `python -m moneytrail …`, and an MCP server for Claude |

```mermaid
flowchart LR
  U[User] -->|uploads CSV / AIS| I[1 Intake]
  I -->|lines: new| L[(Ledger)]
  L --> C[2 Categorise]
  C -->|suggested| L
  U -->|confirm / correct| L
  L -->|confirmed lines only| T[3 Records & Tax<br/>fixed code, no AI]
  T --> A[4 Assistant / Communicate]
  L --> A
  A -->|alerts, answers, review summary| U
  A -.->|official links only| P[Income-tax portal]
  U -->|files, e-verifies and pays themselves| P
```

## The agents

| Agent | Reads | Writes | Uses AI? |
|---|---|---|---|
| 1 Intake | Statement CSV (PDF with Claude), AIS CSV | New ledger lines with file and row; unreadable lines to a "needs you" list | Only for PDFs |
| 2 Categorise | Ledger lines | Category, tax tag, status `suggested`; bills and subscriptions | Only for payees no rule knows |
| 3 Records & Tax | Confirmed lines, AIS, Form 16 figures the user typed | Income statement, tax steps, mismatches, dates, tax items | **Never** ([ADR 0002](adr/0002-tax-maths-in-code-not-ai.md)) |
| 4 Assistant | Ledger and Records & Tax output | Nothing in the ledger (reads only) | Turns questions into searches, writes answers |

## Where the AI agent is

In the website, open **AI Agent** in the workspace navigation. This is one customer-facing coordinator; the four workflows above stay behind the scenes. It reads the user's question, selects relevant local results, explains them in plain language, and can use current web search when online AI is enabled. The user can separately allow relevant personal data to be sent for a personalised answer.

The web AI route is `api/agent.js` (Vercel AI Gateway); its browser-side coordinator and finance context are in `app/index.html`. Intake happens when statements are uploaded, categorisation follows import and user corrections, tax amounts are calculated by fixed code, and alerts/search are read from the same ledger. Suggestions never change records by themselves: any supported change is shown as a button for the user to review and click. The agent cannot file, pay, e-verify, cancel, or move money.

## Ledger line states

`new` → `suggested` (agent) → `confirmed` (user). Tax uses `confirmed` lines only ([ADR 0004](adr/0004-show-unclear-lines-confirmed-only.md)).

## Tax calculation path

Form 16 (typed by user) → otherwise AIS projected to 12 months → otherwise **needs review** (never bank credits, [ADR 0006](adr/0006-salary-from-form16-or-ais-only.md)).
Then: standard deduction → slabs → rebate → marginal relief → 4% cess → round → minus TDS. AIS vs statements differences are calculated both ways.

## Boundaries of trust

- **Uploads and AIS are untrusted:** parsed by code; anything unreadable goes to the user.
- **The AI is untrusted for numbers:** every amount it says must come from a tool.
- **The tax portal is outside:** MoneyTrail links to it in a new tab; the user does everything there ([ADR 0003](adr/0003-never-file-pay-or-hold-credentials.md)).
- **MCP tools are read-only** with input and output checks in code ([ADR 0010](adr/0010-read-only-mcp-server.md)).

## Main files

| File | What |
|---|---|
| `moneytrail/intake.py` | Agent 1: CSV and AIS reading, header names for HDFC/SBI/ICICI/Axis, missing months |
| `moneytrail/categorise.py` | Agent 2: rules, Claude fallback, confirm/correct, recurring payments |
| `moneytrail/records_tax.py` | Agent 3: tax rules for 2026-27, income statement, AIS mismatches, tax items, dates |
| `moneytrail/filing_guide.py` | Filing checklist; names a form only for a verified tax year |
| `moneytrail/communicate.py` | Agent 4: alerts, search, review pack |
| `moneytrail/mcp_server.py` | The agents as five read-only MCP tools |
| `moneytrail/ledger.py` | SQLite schema, tax-year helpers |
| `app/index.html` | The whole web app |
