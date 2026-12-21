# MoneyTrail unit economics

The cost of each agent, and the gross margin on the **₹999-a-year subscription** from the [MoneyTrail deck](MoneyTrail_PPT.pdf). It is worked out for India and for a real business at scale, not just for the class project.

- **Spreadsheet with live formulas:** [MoneyTrail-unit-economics.xlsx](MoneyTrail-unit-economics.xlsx). Change the blue inputs on the Assumptions sheet and every sheet updates.
- **Same model in code:** `python scripts/unit_economics.py`.

Prices were checked on 21 December 2026. ₹88 = US$1. All figures are per subscriber per year unless stated.

> The Roast Room ([ADR 0008](adr/0008-free-tracker-paid-tax-pack.md)) also looked at a free tracker plus a paid tax pack. This page follows the deck: one ₹999 yearly plan.

## The answer

| | ₹ per subscriber a year |
|---|---|
| User pays (GST included) | 999 |
| GST to the government (18%) | −152 |
| **Net revenue** | **847** |
| Cost to serve: four agents, payments, support, trials | −346 |
| **Gross profit** | **500** |
| **Gross margin** | **59%** |

- **The biggest cost is Account Aggregator (AA) fees: about ₹130 per subscriber.** That assumes half of subscribers link 2 bank accounts with a monthly refresh. If everyone uploads statements instead, the gross margin is 78%. If everyone links banks, it is 40%.
- **AI is cheap:** about ₹33 a year across all agents (web search included), because Records & Tax uses no AI and Categorise asks the AI once per new payee.
- **A subscriber is worth about ₹1,095 over three years** if 70% renew each year. So we can spend **up to ₹365 to win one** (LTV:CAC of 3), and ₹400 of marketing is earned back in under 10 months.

## Cost of each agent

| Agent | What it does | Main cost | ₹ a year | Share of the ₹847 we keep |
|---|---|---|---|---|
| **1 · Intake** | Reads statements, Form 16 and AIS; links banks | AA fees ₹130; AI reading 45 PDF pages ₹3; storage ₹0.5 | **134** | 15.8% |
| **2 · Categorise** | Sorts every payment and learns from corrections | AI for about 120 new payees a year (rules and learned payees cost nothing) | **0.8** | 0.1% |
| **3 · Records & Tax** | Income statement, tax estimate, filing guide | Fixed code, no AI (₹0.1); a CA reviews the bigger 10% of cases at ₹300 (₹30) | **30** | 3.6% |
| **4 · Communicate (Fixby)** | Answers, alerts, reminders | AI answers ₹16; web search ₹12; 48 emails ₹4.5; 6 SMS reminders ₹1.4 | **35** | 4.1% |
| **All four agents** | | | **199** | **23.5%** |

US-dollar costs include 18% GST on imported services. MoneyTrail can claim that GST back once it is GST-registered, which would lower these figures a little.

## The ₹999 subscription, line by line

| Line | ₹ | % of net |
|---|---|---|
| Net revenue | 847 | 100% |
| Agent 1 · Intake | −134 | 15.8% |
| Agent 2 · Categorise | −1 | 0.1% |
| Agent 3 · Records & Tax | −30 | 3.6% |
| Agent 4 · Communicate | −35 | 4.1% |
| Payment gateway (Razorpay 2% + GST on the fee) | −24 | 2.8% |
| Customer support (about 15 minutes a year) | −50 | 5.9% |
| Refund and dispute reserve (3%) | −25 | 3.0% |
| Database above 1 lakh users (Supabase) | −4 | 0.5% |
| Hosting share (Vercel) | −2 | 0.2% |
| Free trials that do not convert (3 one-month trials per subscriber) | −42 | 5.0% |
| **Cost to serve** | **−346** | **40.9%** |
| **Gross profit** | **500** | **59.1%** |

## Gross margin by price and bank linking

| Share linking banks by AA | ₹499 | ₹799 | **₹999** | ₹1,299 |
|---|---|---|---|---|
| 0% (all upload) | 62% | 74% | 78% | 82% |
| 25% | 43% | 62% | 69% | 75% |
| **50%** | 24% | 50% | **59%** | 67% |
| 75% | 5% | 38% | 50% | 60% |
| 100% | −15% | 26% | 40% | 52% |

At ₹499 with AA linking, MoneyTrail loses money on every subscriber. That makes ₹999 the floor if bank linking is part of the plan. Statement upload is far cheaper, so keep it as the default. Offer AA linking as a convenience, or only to subscribers on a higher plan.

## As we scale

**Scale** means 1% of the 5.9 crore ITR-1/2 filers, the same estimate as in the deck.

| | Launch | Early | Growth | Scale |
|---|---|---|---|---|
| Subscribers | 1,000 | 10,000 | 1,00,000 | 5,90,000 |
| New subscribers this year | 1,000 | 9,300 | 93,000 | 5,20,000 |
| Fixed costs a month | ₹14,700 | ₹60,000 | ₹5 lakh | ₹15 lakh |
| Marketing per new subscriber | ₹150 | ₹250 | ₹350 | ₹400 |
| Net revenue | ₹8.5 lakh | ₹85 lakh | ₹8.5 crore | ₹50 crore |
| Gross profit (59%) | ₹5.0 lakh | ₹50 lakh | ₹5.0 crore | ₹29.5 crore |
| Fixed costs | −₹1.8 lakh | −₹7.2 lakh | −₹60 lakh | −₹1.8 crore |
| Marketing | −₹1.5 lakh | −₹23 lakh | −₹3.3 crore | −₹20.8 crore |
| **EBITDA (before income tax)** | **₹1.7 lakh** | **₹20 lakh** | **₹1.1 crore** | **₹6.9 crore** |
| Subscribers needed to cover fixed costs | 353 | 1,440 | 12,000 | 36,000 |

What each stage pays for in fixed costs:

- **Launch:** Vercel Pro, Supabase Pro, a domain, company compliance and a security test. The founders are unpaid.
- **Early:** adds part-time support, the AA partner's monthly minimum and a privacy (DPDP) review.
- **Growth:** a small team (engineers, support, content).
- **Scale:** a team of about 12, plus a full audit and legal retainer.

Revenue arrives at sign-up and renewal, but filing season (June and July) brings the most new subscribers and support load. Keep 9 months of fixed costs in cash before hiring.

## A to Z: every cost

| # | Cost | Agent / area | Price | Source |
|---|---|---|---|---|
| A | AI reading PDF statements, Form 16, AIS | Intake | Claude Haiku 5.5: $0.10 / $0.50 per million tokens | [Anthropic](https://platform.claude.com/docs/en/about-claude/pricing) |
| B | Account Aggregator fees through a TSP or FIU partner | Intake | About ₹5–15 per consent and per fetch; billed per successful fetch per account | [Sahamati FAQ](https://sahamati.org.in/faq/), [estimate](https://javajack.github.io/b2b-lending-india/04-integrations/account-aggregator/) |
| C | Document storage | Intake | $0.021 per GB a month; 100 GB included on Pro | [Supabase](https://supabase.com/pricing) |
| D | AI categorising of new payees | Categorise | gpt-4o-mini: $0.15 / $0.60 per million tokens | [OpenAI](https://developers.openai.com/api/docs/pricing) |
| E | Tax maths and records | Records & Tax | Fixed code, no AI | [ADR 0002](adr/0002-tax-maths-in-code-not-ai.md) |
| F | CA review of bigger cases | Records & Tax | ₹300 per review assumed; CAs charge ₹500–1,500 for a full salaried return | [Market rates](https://www.aaptaxlaw.com/accounting-software/itr-filing-charges-ca-fees-online-platforms.html) |
| G | AI answers | Communicate | gpt-4o-mini through Vercel AI Gateway, no markup | [OpenAI](https://developers.openai.com/api/docs/pricing) |
| H | Web search | Communicate | Parallel: fast $1, advanced $5 per 1,000 searches (fast is free until 31 Jan 2027) | [Vercel](https://vercel.com/changelog/parallel-web-search-is-now-on-ai-gateway) |
| I | Email alerts | Communicate | Free up to 3,000 a month; Pro $20 for 50,000; $0.90 per 1,000 extra | [Resend](https://resend.com/pricing) |
| J | SMS reminders (needs DLT registration) | Communicate | ₹0.15–0.25 + GST | [MSG91](https://msg91.com/help/what-is-the-charge-per-sms-are-failed-sms-also-charged) |
| K | GST on our sales | Subscription | 18%, so ₹152 of every ₹999. Registration is required above ₹20 lakh turnover; register earlier to issue invoices | GST law |
| L | GST on imported services | All agents | 18% IGST on US-dollar services; claimable once registered | GST law |
| M | Payment gateway | Subscription | Razorpay 2% + GST on the fee, so ₹23.60 on ₹999 | [Razorpay](https://razorpay.com/pricing) |
| N | Database and sign-in | Platform | Supabase Pro $25 a month with 1 lakh monthly users, then $0.00325 each | [Supabase](https://supabase.com/pricing) |
| O | Hosting | Platform | Vercel Pro $20 a month plus $20 per extra seat. The free Hobby plan is non-commercial | [Vercel](https://vercel.com/docs/plans/pro-plan) |
| P | Customer support | Subscription | About ₹50 per subscriber a year | Assumption |
| Q | Refund and dispute reserve | Subscription | 3% of net price | Assumption |
| R | Free trials that do not convert | Subscription | 1 month of use × 3 trials per subscriber | Assumption |
| S | Company set-up, accounts, ROC filings, audit | Fixed | About ₹15,000 once, then about ₹48,000 a year | Typical CA fees |
| T | Legal: privacy policy, terms, DPDP Act, AA partner contract | Fixed | About ₹30,000 once, then a retainer | Assumption |
| U | Security test (VAPT); CERT-In-empanelled when an AA partner asks | Fixed | ₹40,000–1.5 lakh a year | [Security Boulevard](https://securityboulevard.com/2026/11/how-much-does-a-vapt-cost-in-india/) |
| V | Marketing | Per new subscriber | ₹150–400 assumed; paid BFSI ads in India often cost more | [exchange4media](https://www.exchange4media.com/marketing-news/2026inreview-rising-acquisition-costs-rewrite-bfsi-marketing-playbook-161096.html) |
| W | Team | Fixed | Founders unpaid at Launch; see the stages | Assumption |
| X | Income tax on profit | After EBITDA | 25% for small companies | Not in the tables |

## Risks these numbers hide

- **Bank linking needs a regulated partner.** Only regulated entities can receive data through Account Aggregator, so MoneyTrail must work through a licensed FIU or TSP. Its fees and monthly minimums decide the margin more than anything else.
- **Renewal is unproven.** The deck's riskiest assumption is that people pay ₹999 a year. The 70% renewal rate and 25% trial conversion are guesses until the 20-person pre-order test.
- **Prices change.** The free web search ends on 31 January 2027. AI and hosting prices move several times a year.
- **Data protection.** AI answers send a short summary of the user's finances to the AI provider, so the DPDP Act consent and the privacy policy must say so. Real customer data never goes into the repository.
- **Regulated work stays out.** MoneyTrail never files, pays or e-verifies for the user, and never asks for passwords, OTPs or UPI PINs. The user submits; a CA reviews bigger cases under their own professional responsibility.

## What to measure next

1. The real AI and AA cost per subscriber on the first 20 users, against ₹33 and ₹130.
2. How many subscribers choose AA linking over upload.
3. The pre-order rate at ₹999, then trial conversion and renewal.
4. Cost per new subscriber for each channel (content, referral, employer).
