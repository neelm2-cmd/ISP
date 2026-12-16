# ADR 0006: Gross salary only from Form 16 or AIS

**Status:** Accepted  
**Decided:** 15 Dec 2026 tax accuracy review

## Context

Bank credits are take-home pay after TDS and other deductions. Multiplying them up to a year understates gross salary and gives a confident but wrong tax figure.

## Decision

Gross salary and TDS come from Form 16 figures typed by the user, or from AIS (projected to 12 months from the AIS date, with that assumption shown). Never from bank credits. If salary, TDS or the tax year is missing or inconsistent, the page says "Calculation needs review" and shows no balance.

## Consequences

- Every input shows its source and date.
- A new user with only a bank statement sees no tax figure until they add AIS or Form 16.
