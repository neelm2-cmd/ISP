# Planning: MoneyTrail

Where we are and what comes next. Business dates come from the [Roast Room verdict](roast-room/verdict.md).

## Done

| When | What |
|---|---|
| Session 2 | Picked MoneyTrail from three ideas (gold advisory, crypto paper trader, MoneyTrail) |
| Session 4–5 | Spec ([SPEC.md](SPEC.md)), grilling of Agent 1 with 14 decisions ([GRILLING.md](GRILLING.md)) |
| Milestone 1 | Four agents in Python and the web app, demo account, tests ([MILESTONE-1.md](MILESTONE-1.md)) |
| 15 Dec 2026 | Roast Room: GO on "free tracker, paid tax pack" |
| 15 Dec 2026 | Honest tax page: sources, rebate steps, AIS scenarios, "Prepare my filing" |
| 16 Dec 2026 | Session 6: MoneyTrail as a read-only MCP server |

## Next

| By | What | Owner |
|---|---|---|
| This week | Each founder signs up 7 salaried people and sits with them through the first upload | Neel, Mansi, Aum |
| Before first real upload | Uploaded statements deleted after processing; any CA referral fee shown on screen | Team |
| 31 Jan 2027 | AI cost per user measured (target under ₹20 a year); free chat capped; check 5 of 20 upload a second month | Team |
| 31 Mar 2027 | Pre-sale to 100 people: ₹999 vs ₹499; at least 10 prepay | Team |
| 30 Apr 2027 | Lock the price | Team |
| When announced | Verify the 2026-27 return forms and due date on the official portal, then switch the guide on | Team |
| July 2027 | Filing season: review packs and CA-assisted filing | Team |

## Product backlog (after the above)

1. Credit-card statements (card bill payments not counted twice)
2. Reading Form 16 PDFs
3. HRA and EPF in the old-regime comparison
4. Account Aggregator bank linking (needs an RBI-licensed partner)
5. Selling to employers (Roast Room option C), after a July case study

## Risks

| Risk | What we do |
|---|---|
| Nobody returns after the first upload | Kill criterion: fewer than 5 of 20 return → rethink as a tax-season tool |
| A wrong tax figure is trusted | Estimates labelled, every step and source shown, "needs review" when inputs are missing |
| Tax rules change | Rules in one file per version, tests on worked examples |
| Personal data leak | No credentials ever; real data never in the repo; delete-all button |
| AI costs too much | Rules first, AI only for unknown payees; chat capped on the free tier |
