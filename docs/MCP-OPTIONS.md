# MCP options for MoneyTrail (researched 16 Dec 2026)

MCP has no single "MCP key". Each MCP server has its own sign-in (OAuth) or API key. Those keys must never be
put in the website's code: the website reaches a server only through the signed-in user's own Claude connectors,
or through a small server of ours that holds the key.

| Server | What it could do for MoneyTrail | Fit | Notes |
|---|---|---|---|
| **MoneyTrail's own** (`moneytrail/mcp_server.py`) | Claude reads tax estimate, tax items, transactions, alerts, checklist | **In use** | Read-only, built in Session 6 |
| **Gmail connector** (user's own, via claude.ai) | Email the user their own limit alert | Good for email | Website can call a connector with the `mcp` capability. Needs the user to connect Gmail; tool names must be read from the connector, not guessed |
| **MSG91** (Indian SMS) | SMS alert when a limit is crossed | Good for SMS in India | Hosted endpoint `mcp.msg91.com` appears in directories; confirm it is MSG91's own. SMS in India needs DLT-registered sender and templates |
| **Twilio** (`twilio-labs/mcp`) | SMS worldwide | Works, less India-specific | Twilio warns against running community Twilio MCP servers next to the official one |
| **Razorpay** | Payments, orders, refunds, settlements of a **merchant** account | Not for us now | Built for businesses taking payments; MoneyTrail never pays (ADR 0003) |
| Account Aggregator (Setu, Finvu…) | Automatic bank data | Later | No MCP server found; needs an RBI-licensed partner (ADR 0005) |

**Recommendation:** pop-up and in-app alerts now (done). Email next, through the user's own Gmail connector, so
MoneyTrail holds no email key. SMS last, through MSG91, from a small server of ours, because SMS needs a paid
account and DLT registration.

Sources: [Twilio MCP listing](https://mcpservers.org/servers/twilio-labs/mcp),
[Razorpay MCP docs](https://razorpay.com/docs/mcp-server),
[MSG91 MCP listing](https://mcpservers.org/servers/msg91-com),
[MSG91 hosted endpoint](https://www.mcpbundles.com/skills/msg91-mcp-72ccf70ba2).
