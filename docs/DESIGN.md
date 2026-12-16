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

## Screens

| Screen | Purpose | Main parts |
|---|---|---|
| Sign in | Enter | Sign in with Claude account, or **Try the demo account** |
| Home | The year at a glance | Headline (tax estimate or "needs review"), four agent cards, money in / spent / saved, months chart, top alerts |
| Transactions | Every line | Search, category filter, confirm or correct, undo |
| Tax | The tax year | See the order below |
| Assistant | Chat | Answers from the user's own data, quick-question chips, official links only |
| Accounts | Data in | Link a bank (upload), upload AIS, upload receipt, missing months, delete all |

## The Tax page, top to bottom

1. **The estimated result first:** one sentence, the balance (or a range when an AIS difference is open), and the advance-tax line.
2. **How this was calculated:** inputs with source and date; each slab; rebate (shown as ₹0 above ₹12 lakh); marginal relief; 4% cess; rounding; TDS.
3. **What needs checking:** missing inputs, AIS differences with two answers ("Yes, it is mine" / "No, the AIS is wrong") and both results, tax items marked **Check**.
4. **Prepare my filing:** documents checklist, Form 16 figures, open items, the user's situation questions, the review summary, and a button that opens the official portal in a new tab.
5. Dates and step-by-step guides.

If salary, TDS or the tax year is missing, the page says **"Calculation needs review"** and shows no balance.

## Status labels

| Label | Meaning |
|---|---|
| Suggested | An agent's guess; not used in tax until confirmed |
| Check | Needs the user (a bank payment is a hint, not proof) |
| Confirmed | The user said yes |

## The assistant's voice

Warm, short (2 to 6 sentences), in the user's language (English, Hindi or Hinglish). Every amount comes from a tool. It never says it has checked something it has not read, and never ends with "Would you like me to…".
