# MoneyTrail: rules for AI coding assistants

MoneyTrail is a personal-finance hub and Indian income-tax guide for salaried people (team: Neel Maheshwari, Mansi Mehta, Aum Gandhi). Live: https://isp-lovat.vercel.app/app/ (app) and https://isp-lovat.vercel.app/ (website).

## Product rules (never break these)
- MoneyTrail explains, prepares checklists and organises information. It never files, e-verifies, pays tax, makes payments or submits forms for the user (docs/adr/0003).
- Never ask for, collect or store net-banking passwords, OTPs, UPI PINs, card details or income-tax portal passwords. Keep the sentence: "MoneyTrail never asks for your net-banking password, OTP, UPI PIN, or card details."
- Estimates and form suggestions are never presented as guaranteed advice.
- Statement lines MoneyTrail cannot read are shown to the user, never guessed (docs/adr/0004).
- Tax maths stays in deterministic code, never in the AI (docs/adr/0002). Change a working tax formula only to fix a verified error, and explain it separately.
- No fake bank or AIS links, no sample values shown as real. Label demo data clearly as demo or simulated data.
- Never put bank statements, tax identifiers or personal financial details in a web search or third-party URL.
- No API keys, secrets or real customer data in the repository; keys live in Vercel environment variables. Private keys never reach browser code.

## Where things are
- `app/index.html`: the whole web app (single file, vanilla JS). `index.html` + `site/`: the 3D product website.
- `api/`: Vercel functions (assistant agent, library search, Supabase config, Google auth).
- `moneytrail/`: Python reference logic (intake, categorise, ledger, records & tax, MCP server).
- `docs/`: product, design, architecture, engineering, planning, and decision records in `docs/adr/`.

## Before you finish a change
- Unit tests: `python -m unittest discover -s tests`
- Fixby's exam: `cd tests/exam && npm install && npm run exam`
- Never weaken a test to make it pass. A fixed `known_failure` in `tests/exam/questions.json` gets its mark removed.
- Work on a branch and open a pull request into `main`; `main` deploys straight to the live site.
