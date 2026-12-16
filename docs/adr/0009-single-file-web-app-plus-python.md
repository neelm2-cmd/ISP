# ADR 0009: One-file web app plus a Python version

**Status:** Accepted  
**Decided:** Milestone 1

## Context

We are not professional developers and need something users can open with one link, while the team also needs code that can be tested.

## Decision

The user app is one HTML file run as a Claude artifact (sign in with Claude, demo account, private per-user storage, Claude through the artifact with no API key in the page). The same agents also exist as a Python package with a command line and tests.

## Consequences

- Anyone can try it with one link and the demo account.
- Tax rules are written twice and must be kept the same; tests and browser checks catch differences.
