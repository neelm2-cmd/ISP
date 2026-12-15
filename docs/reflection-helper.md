# Reflection helper (facts and questions only — write the note yourself)

The assignment says "no use of AI, use your own words". This file has only facts to look back at,
and questions to think about. Write every sentence of the 500 words yourself.

## Part 1 – What happened (facts to remember)

- Idea: MoneyTrail (deck: docs/MoneyTrail_PPT.pdf). 4 agents: Intake, Categorise, Records & Tax, Communicate.
- Spec: docs/SPEC.md (problem, 21 user stories, testing, what is out of scope).
- Grilling: 3 rounds, 14 questions about Intake (docs/GRILLING.md). You accepted all 14 recommended answers.
- One grilling question (Q6, which banks) found a real bug: ICICI and Axis statements could not be read.
- Grilling led to 3 new features: ICICI/Axis support, upload receipt, missing-month warning.
- Tests: 12 automatic tests pass.
- Milestones: 4 on GitHub (2 done, 2 open), 17 issues.

Questions to answer in your own words:
- What did writing the spec and answering the grilling questions *before* building change?
- Which question made you think hardest, and why?
- What surprised you (for example, the ICICI/Axis bug found by asking a question)?
- What would have gone wrong if you had started building straight away?
- What was hard for you as a non-coder, and what helped?

## Part 2 – Pictures of the first version (docs/screenshots/)

1. 1-sign-in.png – sign-in page with the demo account
2. 2-home.png – Home: the 4 agents, totals, alerts
3. 3-transactions-auto-categorised.png – Categorise agent sorting spending automatically
4. 4-tax.png – Records & Tax: old vs new regime, deadlines
5. 5-intake-upload-receipt.png – Intake receipt after an ICICI upload
6. 6-assistant-form-124.png – Communicate agent answering about Form 124 with official links
7. v1_demo.png – first command-line version

## Part 3 – Future features (from your open GitHub issues — pick the ones you want and explain why)

- Credit-card statements without double counting (#15)
- Automatic bank linking through Account Aggregator (#16)
- Delete statements after processing, show any CA fee (#12)
- Limit free AI chat to keep costs low (#11)
- Employer (HR) version (#17)
- Your own ideas: ______

## Part 4 – Roast Room facts (docs/roast-room/verdict.md)

- Question: how should MoneyTrail make money after class? A) ₹999/yr subscription, B) free app + paid tax pack,
  C) sell to employers, D) keep it free.
- Advisors: Hormozi, Paul Graham, Buffett, Gary V. Quick mode, 2 rounds.
- Result: GO on B. Scores A 3.8 · B 7.8 · C 4.4 · D 2.8.
- Round 1 was unanimous for B; in Round 2, Hormozi and Gary V had to argue for C.
- Points raised: charge at tax time, not for the tracker; ₹499 too low to reach ₹3 lakh, test ₹999;
  free users cost AI money; get 20 users who love it before growing; employers later, after a case study.
- Cheapest test: offer the pack to 100 people, half at ₹999 and half at ₹499.

Questions to answer in your own words:
- Which advisor's point changed your thinking most?
- Do you agree with the verdict? What would you do differently?
- What will your team actually do first?
