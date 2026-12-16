# ADR 0001: Four agents, one job each

**Status:** Accepted  
**Decided:** Session 2–4 (deck and spec)

## Context

MoneyTrail must read statements, sort spending, do tax maths and talk to the user. One big agent doing all of this is hard to test, and a mistake in one part (for example a guessed category) could leak into tax.

## Decision

Split the work into four agents with one job each: 1 Intake, 2 Categorise, 3 Records & Tax, 4 Assistant/Communicate. They share one ledger. Only Intake reads documents; only Records & Tax does tax maths; the Assistant only reads.

## Consequences

- Each agent can be tested on its own.
- If a step fails, work stops at that step and the user is told which one.
- Some code is passed between agents through the ledger instead of directly, which is slower to change.
