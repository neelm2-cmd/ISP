# ADR 0010: Agents as read-only MCP tools

**Status:** Accepted  
**Decided:** Session 6, 16 Dec 2026

## Context

Session 6 showed MCP as one plug that lets Claude use our own code as tools. Tools that change things are risky if the AI is wrong or tricked by text in the data.

## Decision

moneytrail/mcp_server.py offers five read-only tools (tax_estimate, tax_items, find_transactions, alerts, filing_checklist). Gates in code: a bad tax year is refused; no balance when inputs need review; absurd data is refused. .claude/settings.json allows only these tools.

## Consequences

- Claude Code can answer from the real ledger with the same numbers as the app.
- No tool can change data, so a tricked AI can at worst give a wrong answer.
- Tools that change data (for example confirming lines) would need a new decision and a person's approval.
