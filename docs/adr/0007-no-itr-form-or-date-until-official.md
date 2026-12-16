# ADR 0007: No return form or exact due date until official

**Status:** Accepted  
**Decided:** 15–16 Dec 2026

## Context

Tax year 2026-27 falls under the Income-tax Act, 2025. The Income Tax Department says its return forms will be notified before the due date; they were not out yet, and we could not open the official pages from our build environment.

## Decision

MoneyTrail names a return form only for a tax year whose rules were read on the official page (verified_on set). For 2026-27 it says the return is expected to be due in July 2027 and links to the official portal. It gives a documents checklist and checks before submitting instead.

## Consequences

- We never send a user to the wrong form.
- Someone must read the official pages when they come out and switch the guide on.
