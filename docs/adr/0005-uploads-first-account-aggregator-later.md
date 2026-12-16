# ADR 0005: Uploads first, bank linking later

**Status:** Accepted  
**Decided:** Grilling Q3, Milestone 1

## Context

Automatic bank linking in India goes through the Account Aggregator system, which needs an RBI-licensed partner. We do not have one for version one.

## Decision

Version one takes uploaded statement CSVs (HDFC, SBI, ICICI, Axis) and the AIS file. A receipt after each upload shows what was added and which months are missing. Account Aggregator linking comes later.

## Consequences

- We can ship and test now with no partner.
- Users must download and upload files themselves, and may forget months (so missing months are flagged).
