# MoneyTrail unit economics

Spreadsheet version with live formulas: [MoneyTrail-unit-economics.xlsx](MoneyTrail-unit-economics.xlsx) (change the blue inputs on the Assumptions sheet).

What it costs to serve one user and what one user earns us, from A to Z, for MoneyTrail as a real business rather than a class project. Every number comes from `scripts/unit_economics.py`. Change an assumption there, run it again, and update this page.

Prices were checked on 21 December 2026 and change often, so re-check them before quoting. ₹88 = US$1. All figures exclude income tax on profit.

## The answer in five lines

- **A free user costs about ₹14 a year** in the worst case (AI, database, email). That is within the ₹20 target in [PLANNING.md](PLANNING.md).
- **A ₹999 tax pack leaves about ₹750** after GST, payment fees, AI, support and a refund reserve. That is 89% of what we keep after GST.
- **A ₹1,999 CA-assisted filing leaves about ₹923** after paying the CA ₹600.
- **With 8% of sign-ups paying, each sign-up is worth about ₹58 in year one.** That means we can spend **at most about ₹41 to get one sign-up** (LTV:CAC of 3). Paid ads in Indian fintech cost far more, so growth has to come from content, referrals and employers.
- **Break-even needs about 630 paying users a year at the Early stage (₹38,000 a month in fixed costs).** At 1 lakh users the business only breaks even once marketing is counted. At 10 lakh users it makes about ₹1.75 crore in operating profit.

## How MoneyTrail makes money

This is the model the team decided in the Roast Room ([verdict](roast-room/verdict.md), [ADR 0008](adr/0008-free-tracker-paid-tax-pack.md)).

| Stream | Price (GST included) | We keep after 18% GST | Who pays |
|---|---|---|---|
| Free tracker | ₹0 | ₹0 | Everyone, all year |
| Tax review pack | ₹999 (testing ₹499 against it) | ₹847 | Salaried user, once a year at filing |
| CA-assisted filing (upsell) | ₹1,999 | ₹1,694 | 25% of pack buyers (assumed) |
| Employer plan (later) | ₹30 per employee per month | ₹305 per employee per year | HR team |

## A to Z: every cost

**Variable** costs grow with each user. **Fixed** costs are paid every month whatever the user count.

| # | Cost | Type | Price | Per user | Source |
|---|---|---|---|---|---|
| A | AI answers (gpt-4o-mini via Vercel AI Gateway, no markup) | Variable | $0.15 / $0.60 per million input / output tokens | ₹0.08 a question; ₹0.15 with a search step | [OpenAI](https://developers.openai.com/api/docs/pricing) |
| B | Web search for current facts (Parallel through AI Gateway) | Variable | Fast $1, advanced $5 per 1,000 searches (fast is free until 31 Jan 2027) | ₹0.09 to ₹0.44 a search | [Vercel changelog](https://vercel.com/changelog/parallel-web-search-is-now-on-ai-gateway), [Parallel](https://docs.parallel.ai/getting-started/pricing.md) |
| C | AI categorising of new payees | Variable | Same model; rules first, AI only for unknown payees, answer reused | ₹0.06 a month | Our design ([ADR 0002](adr/0002-tax-maths-in-code-not-ai.md)) |
| D | Database and sign-in (Supabase Pro) | Fixed + variable | $25 a month with 1 lakh monthly users included, then $0.00325 per user | ₹0.29 a month per active user above 1 lakh | [Supabase](https://supabase.com/pricing) |
| E | Database compute upgrades | Fixed | Micro is included; bigger instances cost more per month | Stage table below | [Supabase](https://supabase.com/pricing) |
| F | Hosting, functions and bandwidth (Vercel Pro) | Fixed + variable | $20 a month with 1 seat and $20 of usage; $20 per extra seat | Small: the app page is about 356 KB | [Vercel](https://vercel.com/docs/plans/pro-plan) |
| G | Email: receipts, alerts, filing reminders (Resend) | Fixed + variable | Free up to 3,000 a month; Pro $20 for 50,000; overage $0.90 per 1,000 | ₹0.32 a month at 4 emails (₹0.04 on Amazon SES at scale) | [Resend](https://resend.com/pricing) |
| H | SMS, optional (MSG91, needs DLT registration) | Variable | ₹0.15 to ₹0.25 per SMS plus GST | ₹0 now (sign-in is Google) | [MSG91](https://msg91.com/help/what-is-the-charge-per-sms-are-failed-sms-also-charged) |
| I | Payment gateway (Razorpay) | Variable | 2% plus 18% GST on the fee, for UPI and cards | ₹23.60 on ₹999 | [Razorpay](https://razorpay.com/pricing) |
| J | GST on our own sales | Variable | 18% on software services; registration required above ₹20 lakh turnover (register early so we can issue invoices) | ₹152 of every ₹999 | GST law |
| K | Partner CA for CA-assisted filing | Variable | Independent CAs charge ₹500 to ₹1,500 for a salaried return; we assume ₹600 at volume | ₹600 per CA-assisted filing | [Market rates](https://www.aaptaxlaw.com/accounting-software/itr-filing-charges-ca-fees-online-platforms.html) |
| L | Customer support | Variable (seasonal) | About 10 minutes per paid user at ₹200 an hour; 20 minutes for CA-assisted | ₹35 per pack, ₹60 per CA filing | Assumption |
| M | Refund guarantee reserve | Variable | 3% of net price, for "refund if a CA finds an AIS mismatch we missed" | ₹25 per pack | [Verdict](roast-room/verdict.md) |
| N | Domain | Fixed | About ₹1,200 a year | — | Registrar |
| O | Company: Pvt Ltd set-up, then accounts, ROC filings and audit | Fixed | About ₹15,000 once, then about ₹48,000 a year | — | Typical CA fees |
| P | Legal: privacy policy, terms, DPDP Act review | Fixed | About ₹30,000 once, then a retainer as we grow | — | Assumption |
| Q | Security test (VAPT), yearly; CERT-In-empanelled when a bank partner asks | Fixed | ₹40,000 to ₹1.5 lakh a year for one web app | — | [Security Boulevard](https://securityboulevard.com/2026/11/how-much-does-a-vapt-cost-in-india/) |
| R | Secret scanning, CI, Fixby's exam | Fixed | ₹0 (GitHub Actions, Gitleaks) | — | Already built |
| S | Monitoring and AI tracing (Sentry, Langfuse) | Fixed | Free tiers first; about ₹8,000 a month at the Growth stage | — | Vendor plans |
| T | People: engineers, support, growth | Fixed | Founders unpaid at Launch; see stages | — | Assumption |
| U | Marketing to get new users | Per sign-up | ₹0 (by hand) to ₹40 blended per sign-up; paid Meta ads alone cost about ₹500 per customer | See stages | [exchange4media](https://www.exchange4media.com/marketing-news/2026inreview-rising-acquisition-costs-rewrite-bfsi-marketing-playbook-161096.html) |
| V | Bank linking via Account Aggregator (later, only through a regulated partner) | Variable | About ₹5 to ₹15 per consent plus ₹5 to ₹15 per fetch; the new AA fee model bills per successful fetch | About ₹240 a year for a monthly refresh, so only for a paid tier | [Sahamati FAQ](https://sahamati.org.in/faq/), [estimate](https://javajack.github.io/b2b-lending-india/04-integrations/account-aggregator/) |
| W | Income tax on profit (25% for small companies) | On profit | — | — | Not in the tables |

## One user, one year

### A free user (worst case: active every month)

| Item | ₹ per month | ₹ per year |
|---|---|---|
| 4 questions to Fixby, 1 with a web search | 0.49 | 5.9 |
| Categorising about 10 new payees | 0.06 | 0.7 |
| Database above the free 1 lakh users | 0.29 | 3.4 |
| 4 emails | 0.32 | 3.8 |
| **Total** | **1.15** | **about 14** |

To keep this cost down, the free tier caps chat at a few questions a month, and the tax maths and rule-based alerts cost almost nothing.

### A paying user

| ₹ per sale | Tax pack ₹999 | CA-assisted ₹1,999 |
|---|---|---|
| Kept after 18% GST | 847 | 1,694 |
| Payment gateway | −24 | −47 |
| AI in filing season (30 questions, 10 searched) | −8 | −8 |
| Partner CA | — | −600 |
| Support | −35 | −60 |
| Refund reserve (3%) | −25 | −51 |
| Hosting share | −5 | −5 |
| **Contribution** | **750 (89%)** | **923 (55%)** |

Blended (75% pack, 25% CA-assisted), a paying user leaves **₹793** a year.

### Lifetime value and the most we can spend to get a user

- If 60% of buyers come back next filing season, a paying user is worth ₹793 × (1 + 0.6 + 0.36) = **₹1,555 over three years**.
- At a healthy LTV:CAC of 3, we can spend up to **₹518 to win a paying user**.
- With 8% of sign-ups paying, that is **₹41 per sign-up**.

| Price | Sign-ups who pay | Year-one profit per sign-up | Most we can spend per sign-up |
|---|---|---|---|
| ₹499 | 4% | ₹14 | ₹13 |
| ₹499 | 8% | ₹34 | ₹26 |
| ₹499 | 12% | ₹54 | ₹39 |
| ₹999 | 4% | ₹26 | ₹21 |
| **₹999** | **8%** | **₹58** | **₹41** |
| ₹999 | 12% | ₹90 | ₹62 |

At ₹499 the pack earns less than half as much per buyer, and paid ads become impossible. This supports testing ₹999 first.

## As we scale

Assumptions: 40% of registered users are active in a month, 8% buy the pack each year, and 25% of buyers take the CA-assisted filing.

| Stage | Registered users | Paying users | Employer seats | Fixed costs per month |
|---|---|---|---|---|
| Launch | 1,000 | 80 | 0 | ₹14,700: base tools ₹4,100 (Vercel Pro, Supabase Pro, domain), compliance ₹10,500; founders unpaid |
| Early | 10,000 | 800 | 0 | ₹38,000: tools ₹8,000 (2 Vercel seats, small database, Resend Pro), compliance ₹15,000, part-time support ₹15,000 |
| Growth | 1,00,000 | 8,000 | 5,000 | ₹3.8 lakh: 2 engineers, 1 support, 1 content/growth (₹2.9 lakh), tools and tracing ₹33,000, compliance ₹25,000, office ₹30,000 |
| Scale | 10,00,000 | 80,000 | 50,000 | ₹12.5 lakh: team of about 9 (₹8.5 lakh), infrastructure base ₹1.9 lakh, compliance ₹60,000, office ₹50,000 |

| ₹ lakh per year | Launch | Early | Growth | Scale |
|---|---|---|---|---|
| Revenue (after GST) | 0.8 | 8.5 | 99.9 | 999.3 |
| Variable costs | −0.3 | −2.5 | −26.4 | −273.9 |
| Gross margin | 70% | 70% | 74% | 73% |
| Fixed costs | −1.8 | −4.6 | −45.6 | −150.0 |
| Marketing (₹0 / 10 / 30 / 40 per sign-up) | 0 | −1.0 | −30.0 | −400.0 |
| **Operating profit** | **−1.2** | **+0.4** | **−2.0** | **+175.5** |

What the stages show:

- **Launch loses about ₹1.2 lakh a year.** That is the cost of learning. Break-even at Launch costs needs about 244 paying users.
- **The Growth stage is the dangerous one.** Hiring a team before marketing gets cheap makes the business lose money again. Hire only once organic sign-ups and employer deals are proven.
- **At Scale, marketing is the biggest cost (₹4 crore).** Keeping cost per sign-up near ₹40 is the whole game.
- **Revenue arrives in June and July** (filing season), while costs run all year. Keep 9 months of fixed costs in cash before hiring.

## What moves the numbers most

| Lever | Effect |
|---|---|
| Share of sign-ups who pay (4% → 12%) | Year-one profit per sign-up goes from ₹26 to ₹90 |
| Price (₹499 → ₹999) | Pack contribution goes from ₹351 to ₹750 |
| Marketing cost per sign-up | Every ₹10 more per sign-up costs ₹1 crore a year at Scale |
| Employer seats | ₹285 a year each, no marketing, paid all year: the best fix for the July-only revenue |
| Email provider at scale | Moving from Resend overage to Amazon SES cuts email from about ₹3.8 to ₹0.4 per user per year |
| Free chat cap | Each extra free question per active user per month adds about ₹1 a year |
| Bank linking through Account Aggregator | About ₹240 a year per linked user: only worth it in a paid "auto-sync" tier |

## Risks these numbers hide

- **Retention is unproven.** The 60% renewal figure is a guess. The kill criteria in the [verdict](roast-room/verdict.md) (fewer than 5 of 20 users returning for a second month) still apply.
- **Prices change.** AI and hosting prices change several times a year. The free web search ends on 31 January 2027.
- **Vercel's free Hobby plan is for non-commercial use only.** Move to Pro before charging anyone.
- **Data protection.** AI answers send a short summary of the user's finances to the AI provider, so the DPDP Act consent and the privacy policy must say so. Real customer data never goes into the repository.
- **Refunds and disputes** in a bad filing season could exceed the 3% reserve.
- **Regulated work stays out.** MoneyTrail never files, pays or e-verifies for the user, and never asks for passwords, OTPs or UPI PINs. The CA partner files, under their own professional responsibility.

## What to measure next

1. Real AI cost per active user on the first 20 users (log tokens per question), against the ₹14 estimate.
2. The pack conversion rate from the ₹999 vs ₹499 pre-sale.
3. Second-month return rate and next-season renewal rate.
4. Cost per sign-up for each channel (content, referral, employer).
