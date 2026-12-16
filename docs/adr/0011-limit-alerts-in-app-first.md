# ADR 0011: Limit alerts in the app first; email and SMS through MCP later

**Status:** Accepted  
**Decided:** 16 Dec 2026

## Context

Users want to set a monthly limit per category (for example Food ₹5,000) and be told when they cross it, by pop-up, email or SMS.
Email and SMS need a sending service with its own key. The website runs in the user's browser, so a key put there could be copied by anyone.

## Decision

Limits are saved with the user's data. Agent 4 checks the latest month in the statements: a warning at 80%, and an alert plus a pop-up when the limit is crossed.
Email and SMS are not built yet. Email will go through the user's own Gmail connector (no key held by MoneyTrail); SMS through MSG91 from a small server of ours. See [MCP options](../MCP-OPTIONS.md).

## Consequences

- Works today with no new account, cost or key.
- Alerts are seen only when the user opens MoneyTrail, and only after the month's statement is uploaded.
- Email/SMS will need the user's consent, and SMS needs DLT registration in India.
