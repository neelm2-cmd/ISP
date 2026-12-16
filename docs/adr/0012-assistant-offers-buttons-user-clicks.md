# ADR 0012: The assistant offers buttons; the user clicks to change anything

**Status:** Accepted  
**Decided:** 16 Dec 2026

## Context

Users want the assistant (agent 4) to act like an in-app helper: "set my food limit to 5,000" should just work, and it should reach every agent's data and look things up on the internet.
If the AI changed settings by itself, a misunderstood message, or text hidden in an uploaded file, could change the user's data.

## Decision

- The assistant reads every agent's data through tools (payments, bills, tax, tax items, filing, limits, alerts).
- To change something it calls `offer_actions`, which shows buttons: set or remove a limit, move a payee to another category, answer an AIS question, use Form 16 figures, open a page. Each button is checked in code (known category, sensible amount) and **runs only when the user clicks it**.
- It cannot delete data, pay, cancel subscriptions or move money.
- `web_search` looks up public facts (rules, rates, dates). It runs as a separate request with no access to the user's data, the query must not contain personal details, and sources are shown as links.
- Without AI, simple requests ("set my food limit to 5000", "suggest limits") still get buttons from rules.

## Consequences

- One click instead of finding the setting, and the user stays in control.
- A wrong suggestion costs a click on "No", not a wrong change.
- Web answers can be wrong or out of date; they are labelled as from the web, with sources.
