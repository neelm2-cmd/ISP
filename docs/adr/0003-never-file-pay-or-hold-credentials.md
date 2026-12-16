# ADR 0003: Never file, pay, e-verify or hold credentials

**Status:** Accepted  
**Decided:** Grilling Q5, safety rules

## Context

MoneyTrail handles personal money data. If it could log in to a bank or the tax portal, a bug, a hacked account or a tricked AI could move money or file a wrong return.

## Decision

MoneyTrail never pays, cancels, files, e-verifies or moves money, and never asks for or stores bank or portal passwords, OTPs, UPI PINs or card details. It prepares a checklist and a review summary and opens the official portal in a new tab; the user does the rest.

## Consequences

- The worst case of an AI mistake is a wrong suggestion, not a wrong payment.
- Users must do the last step themselves, which is less convenient.
- The product cannot offer one-click filing.
