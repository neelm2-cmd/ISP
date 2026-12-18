# Design: MoneyTrail

How MoneyTrail looks and talks. See [Product](PRODUCT.md) for what it does and [Architecture](ARCHITECTURE.md) for how.
Wireframes: [docs/wireframes](wireframes/) (open `index.html`, or the PNG per screen). Screenshots: [docs/screenshots](screenshots/).

## Principles

1. **Plain words.** Written for someone who is not an accountant: "Tax still to pay", not "net liability".
2. **Show the source.** Every figure says where it came from: file and row, AIS with its date, or "Form 16, entered by you".
3. **Ask, don't guess.** Unreadable lines, missing salary and AIS mismatches become questions for the user.
4. **The user decides.** Agents suggest; the user confirms. Nothing is filed, paid or sent by the app.
5. **Honest about certainty.** Estimates are called estimates. Demo data says "Illustrative estimate — demo data" on every tax figure.
6. **Works on a phone.** Tested at 400 px wide with no sideways scrolling; buttons at least 44 px tall.

## Look

Clean white with indigo (`#4f46e5`) buttons, links and chart bars; a light grey sidebar on a laptop and a bottom bar on a phone. A matching dark mode follows the device setting. Yellow marks demo data and "Expected" dates; red marks a crossed limit. No agent names are shown to the user.

## Screens

| Screen | Purpose | Main parts |
|---|---|---|
| Sign in | Enter | One statement, **Continue with your Claude account**, **Try the demo**, Google greyed out ("not available yet"), the no-credentials promise |
| Accounts | Data in (first screen after sign-in) | Three setup steps, bank linking marked "Not live yet", CSV upload, import receipt with Undo, optional AIS upload, account list |
| Overview | The year at a glance | Money in / spent / saved, monthly bars, tax estimate (range or "Needs review"), up to three alerts, a quick question box |
| Transactions | Every line | Search, category filter, date / merchant / category / amount, "Suggested" until confirmed, import issues (never guessed), export, limits, bills |
| Income & tax | The tax year | See the order below |
| Assistant | Chat | Answers from the user's own data, ready-made questions, asks before changing anything, sources with date checked |

## The Income & tax page, top to bottom

1. **Income statement:** money in, spent and saved for each month, a total row and a CSV download; income by type beside it.
2. **Tax balance:** one figure (a range while an AIS difference is open) with income counted, taxable income, total tax and TDS.
3. **Folded boxes** that show only their title and a short hint until tapped:
   - **Dates to keep in view:** the tax return date marked "Expected" until announced; advance tax only if it applies; Tax Year vs AY.
   - **Your to-do list:** documents, Form 16 figures, open questions (e.g. the AIS interest), links to log in and to e-Pay Tax on the official portal.
   - **How this estimate was calculated:** inputs with source and date; each slab; rebate; marginal relief; 4% cess; rounding; TDS.
   - **Tax-saving suggestions:** 80C, 80D, HRA and home-loan examples, and payments that might count (old regime only; general information, not advice).
4. **Review summary** in readable sections, a Copy button, and the official e-filing portal.
5. Step-by-step guides.

If salary, TDS or the tax year is missing, the page says **"Calculation needs review"** and shows no balance.

## Status labels

| Label | Meaning |
|---|---|
| Suggested | MoneyTrail's guess; not used in tax until confirmed |
| Check | Needs the user (a bank payment is a hint, not proof) |
| Confirmed | The user said yes |

## The assistant's voice

Warm, short (2 to 6 sentences), in the user's language (English, Hindi or Hinglish). Every amount comes from a tool. It never says it has checked something it has not read, and never ends with "Would you like me to…".

## How categories are chosen

Each transaction shows why it got its category, in this order:
1. **Your choice.** If you changed a payee once, every payment to it follows ("Your choice for this payee").
2. **Merchant rules.** Known merchants and UPI names, such as Swiggy, LIC or Airtel ("Matched "swiggy"").
3. **Payments to a person by UPI.** These are never guessed. They show **Check** and you pick what they were for.
4. **AI suggestion.** Claude gives a category and how sure it is. Below 60% sure, the line goes to Other with **Check**. Above that it shows **Suggested** until you confirm it.

The narration parser reads UPI, NEFT, IMPS, NACH/ACH, ATM, card and bill-pay lines and pulls out the payee name and UPI ID.

## The assistant's library (RAG)

The assistant answers any money or economics question. For general topics it first searches the **MoneyTrail library**: 32 short notes on budgeting, saving, loans, cards, UPI safety, investing basics, insurance, Indian income tax and the economy. Each note has an official source link. The search is BM25 keyword ranking that runs in the browser. For anything current or missing from the library, the assistant uses web search and prefers official sites. MoneyTrail's own code computes every total and tax figure; the AI only explains. Answers are general information, not investment advice. Research and plan: [RESEARCH-ai-categorising-bank-linking.md](RESEARCH-ai-categorising-bank-linking.md).
