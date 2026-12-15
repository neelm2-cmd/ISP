# Grilling stage – Agent 1: Intake

Done with Matt Pocock's `grilling` skill. Claude asked each round of questions with a recommended
answer, and the team decided. Source: [SPEC.md](SPEC.md) and the [deck](MoneyTrail_PPT.pdf).

| # | Question | Decision |
|---|---|---|
| 1 | Which agent is the first agent? | **Intake**: every other agent depends on its data. |
| 2 | Main user? | Salaried person in India with 1–3 bank accounts. |
| 3 | How does data come in? | Uploads now (statement CSV/PDF + AIS); Account Aggregator bank linking later. |
| 4 | A line it can't read? | Show it to the user and ask. Never guess, never skip silently. |
| 5 | What must it never do? | Never ask for bank passwords, OTPs or the income-tax login; never pay, file or move money. |
| 6 | Which banks first? | HDFC, SBI, ICICI, Axis. |
| 7 | PDF statements? | Read with AI; any line the AI is unsure of is treated as unreadable (shown to the user). |
| 8 | Same statement uploaded twice? | Skip lines already saved, even under another file name; say how many. |
| 9 | Where is data kept? | Private to the user only (v1). |
| 10 | Delete everything? | One button wipes all data, plus undo for the last upload. |
| 11 | How do we know it works? | 100% of readable lines with the right date and amount, unreadable lines always flagged, zero duplicates. |
| 12 | Credit-card statements? | v1.1, with card bill payments from the bank not counted twice. |
| 13 | Missing months? | Warn on Home and in the chat: "July and August are missing". |
| 14 | How does the user know it worked? | A receipt after each upload: "135 new, 0 already saved, 1 needs you, covers 1 Apr – 30 Nov". |

## Fact checked during grilling

Q6: Intake matched column names exactly, so ICICI ("Withdrawal Amount (INR )") and Axis ("Tran Date", "DR")
files would have failed. Fixed: column names are now normalised, with a test for ICICI and Axis headers.

## Built from these decisions

- Q6: ICICI and Axis statements now read (app and CLI).
- Q13: "Missing months" notification (app Home/bell, assistant overview, CLI `alerts`).
- Q14: upload receipt with counts and date range (app and CLI `import`).
- Already in place: Q4, Q5, Q8, Q9, Q10. Q12 is planned for v1.1.
