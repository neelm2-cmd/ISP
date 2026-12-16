# ADR 0005: Bank and UPI linking through Account Aggregator; uploads as backup

**Status:** Accepted (updated December 2026)  
**Decided:** Grilling Q3, Milestone 1

## Context

Automatic bank linking in India goes through the Account Aggregator system, which needs an RBI-licensed partner. We do not have one for version one.

## Decision

Version one takes uploaded statement CSVs (HDFC, SBI, ICICI, Axis) and the AIS file. A receipt after each upload shows what was added and which months are missing. Account Aggregator linking comes later.

## Consequences

- We can ship and test now with no partner.
- Users must download and upload files themselves, and may forget months (so missing months are flagged).

## Update, December 2026: the linking flow is in the app

The product idea is to track spending by linking a bank account and UPI, without statements. What we found:

- **Bank:** the only legal, consent-based route in India is the Account Aggregator (AA) system. To go live, MoneyTrail must be a Financial Information User regulated by RBI, SEBI, IRDAI or PFRDA, and pass Sahamati certification, usually through a technical partner such as Setu ([Setu go-live](https://docs.setu.co/data/account-aggregator/licenses-and-go-live/go-live), [Sahamati FIU](https://sahamati.org.in/financial-information-user-fiu)).
- **UPI:** NPCI has no public API for an outside app to read a person's UPI history; UPI APIs are for banks and payment apps only ([NPCI OC-95](https://www.npci.org.in/PDF/npci/upi/circular/2020/OC95-GuidelineonUsageofUPIAPIs.pdf)). UPI payments arrive through the linked bank account's AA data, so no separate UPI link is needed.

So the Accounts page now shows the AA consent screen (what is shared, period, purpose, read-only, stop any time), with Approve, Sync now and Stop sharing:

- **Demo account:** the full flow runs on made-up data and is labelled "demo data".
- **Real account:** the Approve button is disabled and says "Not live yet". We never show a fake live link.
- **CSV upload** stays as the backup until a licensed AA partner is in place.

Next step to go live: a Setu AA sandbox account and a small server that holds its keys (keys never go in the browser), then a regulated partner.
