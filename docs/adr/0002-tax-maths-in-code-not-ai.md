# ADR 0002: Tax maths in fixed code, not the AI

**Status:** Accepted  
**Decided:** Spec, Milestone 1

## Context

Language models can write numbers that look right but are wrong. A wrong tax figure costs the user money or a notice.

## Decision

Records & Tax uses fixed code with the tax rules for the year (slabs, ₹75,000 standard deduction, rebate up to ₹12 lakh with marginal relief, 4% cess). No AI and no internet in this agent. The AI may explain the result but every number comes from the code.

## Consequences

- The same inputs always give the same tax, and it can be tested on worked examples.
- Rules must be updated by hand after every budget (in two places: Python and the web app).
- The AI cannot handle cases the code does not cover, so those go to a CA.
