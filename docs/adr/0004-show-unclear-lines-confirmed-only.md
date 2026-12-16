# ADR 0004: Show unreadable lines; tax uses confirmed lines only

**Status:** Accepted  
**Decided:** Grilling Q4, Q7

## Context

Bank files have odd rows, and AI reading of PDFs can be unsure. A guessed amount in the ledger would flow silently into tax.

## Decision

Any line Intake cannot read is shown to the user and never guessed or skipped. Categorise only suggests; the user confirms. Records & Tax uses confirmed lines only.

## Consequences

- No wrong number enters tax without the user seeing it.
- The user has some work to do (confirming lines).
- Unconfirmed lines are counted and shown so nothing is hidden.
