"""MoneyTrail unit economics for the ₹999-a-year subscription (MoneyTrail PPT): run `python scripts/unit_economics.py`.

Every input is explained in docs/UNIT-ECONOMICS.md; docs/MoneyTrail-unit-economics.xlsx has the same model with live formulas.
"""
FX, FGST, GST = 88, 0.18, 0.18           # ₹ per US$; GST on imported services; GST on our sales
usd = lambda d: d * FX * (1 + FGST)       # a US$ cost, in ₹, with GST
MINI_IN, MINI_OUT = 0.15e-6, 0.60e-6      # gpt-4o-mini $ per token (Categorise, Communicate)
HK_IN, HK_OUT = 0.10e-6, 0.50e-6          # Claude Haiku 5.5 $ per token (Intake reads PDF pages)

# 1 Intake: reads statements, Form 16 and AIS; links banks through Account Aggregator
intake_ai = usd((12*3 + 4 + 5) * (1600*HK_IN + 1000*HK_OUT))
intake_aa = 0.5 * 2 * (12*10 + 10)        # half link 2 accounts: 12 fetches + 1 consent at ₹10
intake_store = usd(0.02 * 0.021 * 12)      # 20 MB of documents
intake = intake_ai + intake_aa + intake_store
# 2 Categorise: rules first, AI only for ~120 new payees a year
categorise = usd(120 * (300*MINI_IN + 30*MINI_OUT))
# 3 Records & Tax: fixed code, no AI; a CA reviews 10% of cases (the bigger ones) at ₹300
records_tax = usd(0.001) + 0.10 * 300
# 4 Communicate (Fixby, alerts, reminders)
comm_ai = usd(120 * (4000*MINI_IN + 600*MINI_OUT) + 24 * (8000*MINI_IN + 900*MINI_OUT + 5/1000))
comm = comm_ai + usd(48 * 0.90/1000) + 6 * 0.20 * (1 + GST)
agents = intake + categorise + records_tax + comm

PRICE = 999
net = PRICE / (1 + GST)
gateway = PRICE * 0.02 * (1 + GST)
support, reserve = 50, 0.03 * net
database, hosting = usd(0.00325 * 12), usd(0.02)
trials = (1/0.25 - 1) * (intake_ai + intake_aa + categorise + comm) / 12   # 3 trials that do not convert, one month each
cogs = agents + gateway + support + reserve + database + hosting + trials
gross = net - cogs
ltv = gross * (1 + 0.7 + 0.7**2)          # 70% renew each year

print(f"Per subscriber per year: Intake ₹{intake:.0f}, Categorise ₹{categorise:.2f}, Records & Tax ₹{records_tax:.0f}, Communicate ₹{comm:.0f}")
print(f"₹{PRICE} plan: kept after GST ₹{net:.0f}, cost to serve ₹{cogs:.0f}, gross profit ₹{gross:.0f}, gross margin {gross/net:.0%}")
print(f"3-year LTV ₹{ltv:.0f}; most we can pay to win a subscriber (LTV:CAC 3) ₹{ltv/3:.0f}\n")
# stage, subscribers, new subscribers this year, fixed ₹/month, marketing ₹ per new subscriber
for n, S, new, fixed, cac in [("Launch", 1_000, 1_000, 14_700, 150), ("Early", 10_000, 9_300, 60_000, 250),
                              ("Growth", 1_00_000, 93_000, 5_00_000, 350), ("Scale", 5_90_000, 5_20_000, 15_00_000, 400)]:
    ebitda = S*gross - 12*fixed - new*cac
    print(f"{n:7} subscribers {S:>8,} revenue ₹{S*net/1e7:6.2f} Cr gross ₹{S*gross/1e7:6.2f} Cr fixed ₹{12*fixed/1e7:5.2f} Cr "
          f"marketing ₹{new*cac/1e7:5.2f} Cr EBITDA ₹{ebitda/1e7:6.2f} Cr")

# self-check: figures quoted in docs/UNIT-ECONOMICS.md
assert (round(intake), round(records_tax), round(comm), round(cogs), round(gross)) == (134, 30, 35, 346, 500)
