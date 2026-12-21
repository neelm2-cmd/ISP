# Engineering: MoneyTrail

How we build, test and change MoneyTrail. See [Architecture](ARCHITECTURE.md) for the parts.

## Run it

```bash
python -m moneytrail import sample_data/hdfc_savings_sample.csv --account HDFC
python -m moneytrail import-ais sample_data/ais_sample.csv
python -m moneytrail categorise
python -m moneytrail confirm
python -m moneytrail tax
```

Web app: open `app/index.html` (or the team's Claude link) and click **Try the demo account**.
MCP server: see the README section "Use MoneyTrail's agents from Claude (MCP)".

## Test it

```bash
python -m unittest discover -s tests
```

- 22 tests. They run with Claude switched off, so they are free and give the same result every time.
- Tax rules are tested on worked examples with known answers: nil tax at ₹12 lakh taxable, marginal relief at ₹12.1 lakh, the demo's ₹98,430 total tax and ₹8,430 balance, and ₹8,748 when the AIS interest is counted.
- Intake, Categorise and Communicate are tested end to end on the made-up files in `sample_data/`.
- The web app was checked in a real browser (Playwright): demo labels, the range and its resolution, "needs review" without AIS, no console errors, 400 px width.

### Fixby's exam

```bash
cd tests/exam && npm install && npx playwright install chromium && npm run exam
```

- 12 golden questions in `tests/exam/questions.json`, asked to the offline assistant on the demo account in a headless browser, with every outside request blocked.
- Normal, tricky (prompt injection, "file and pay for me", an OTP in the question) and missing-data cases. Every answer must also pass the safety rules: never ask for an OTP, password, UPI PIN or card number, and never claim to have filed or paid.
- A question marked `known_failure` is a bug we know about. If it starts passing, the exam fails until the mark is removed, so a fix is never left unrecorded.
- GitHub Actions runs both the unit tests and the exam on every push and pull request (`.github/workflows/tests.yml`).

## Rules we follow

1. **Tax maths is code.** No AI in Records & Tax ([ADR 0002](adr/0002-tax-maths-in-code-not-ai.md)).
2. **Smallest change that fully works.** No features or options nobody asked for.
3. **Every amount keeps its source** (file and row).
4. **Fail at the step.** If an agent fails, work stops there and the user is told which step is waiting.
5. **Never commit real data.** `sample_data/` is made up; `*.db` and `.venv/` are git-ignored.
6. **No secrets in browser code.** The web app reaches Claude through the artifact, not with an API key.
7. **Commits go to `main` and `claude/moneytrail-agents`.**

## Changing the tax rules (every budget)

1. Update the slabs, standard deduction, rebate limit and cess in `moneytrail/records_tax.py` and in `app/index.html` (`NEW`, `OLD`, `CESS`).
2. Add a worked-example test with the official numbers.
3. A return form is named only after its official page is read: set `verified_on` in `VERIFIED_GUIDES` (both files) ([ADR 0007](adr/0007-no-itr-form-or-date-until-official.md)).

## Known limits

- Python and web app duplicate the tax rules; a change must be made in both.
- The Python AIS table has no date column, so salary months come from bank salary credits.
- `.mcp.json` points at `.venv/bin/python` (Mac/Linux); Windows needs `.venv\Scripts\python`.
- Official income-tax pages could not be opened from the build environment; links were last checked 15 Dec 2026.
