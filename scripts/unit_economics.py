"""MoneyTrail unit economics: run `python scripts/unit_economics.py`.

Every number is an assumption explained in docs/UNIT-ECONOMICS.md. Change one, run again, update the doc."""
FX = 88.0                      # ₹ per US$
# AI (gpt-4o-mini through Vercel AI Gateway, no markup): $ per token
IN, OUT = 0.15e-6, 0.60e-6
q_plain = 4000*IN + 600*OUT                       # one question, no web search
q_search = 8000*IN + 900*OUT                      # one question with a search step
S_FAST, S_ADV = 1/1000, 5/1000                    # Parallel search $ per request
free_ai_m = (3*q_plain + 1*(q_search+S_FAST))*FX  # free MAU: 4 questions a month, 1 searched
cat_ai_m = 10*(300*IN+30*OUT)*FX                  # ~10 new payees a month categorised
paid_ai_season = (20*q_plain + 10*(q_search+S_ADV))*FX  # paid user in filing season
supa_mau = 0.00325*FX                             # Supabase per MAU above 100k
email_m = 4*0.90/1000*FX                          # 4 emails a month at Resend overage
print(f"q_plain ₹{q_plain*FX:.3f}  q_search ₹{q_search*FX:.3f}")
print(f"free AI/MAU/month ₹{free_ai_m:.2f}  categorise ₹{cat_ai_m:.3f}  paid season AI ₹{paid_ai_season:.2f}")
print(f"supabase/MAU over 100k ₹{supa_mau:.3f}/month   email ₹{email_m:.3f}/month")
free_year = 12*(free_ai_m+cat_ai_m+supa_mau+email_m)
print(f"free active user, full year, worst case ₹{free_year:.1f}")

# paid tax pack
P = 999; net = P/1.18; pg = P*0.02*1.18
support = 35; refund_res = 0.03*net; infra = 5
contrib_pack = net - pg - paid_ai_season - support - refund_res - infra
print(f"\nTax pack ₹{P}: net of GST ₹{net:.0f}, gateway ₹{pg:.1f}, AI ₹{paid_ai_season:.1f}, support ₹{support}, refund reserve ₹{refund_res:.0f}, infra ₹{infra} -> contribution ₹{contrib_pack:.0f} ({contrib_pack/net:.0%} of net)")
P2 = 1999; net2 = P2/1.18; pg2 = P2*0.02*1.18; ca = 600
contrib_ca = net2 - pg2 - ca - paid_ai_season - 60 - 0.03*net2 - infra
print(f"CA-assisted ₹{P2}: net ₹{net2:.0f}, gateway ₹{pg2:.1f}, CA ₹{ca}, support ₹60 -> contribution ₹{contrib_ca:.0f} ({contrib_ca/net2:.0%})")
b2b_net = 30*12/1.18; b2b_cost = 12*(free_ai_m*2+cat_ai_m+supa_mau+email_m)
print(f"B2B seat ₹30/month: net ₹{b2b_net:.0f}/yr, cost ₹{b2b_cost:.0f}/yr -> contribution ₹{b2b_net-b2b_cost:.0f}")

# blended per 100 sign-ups
conv, ca_share, renew = 0.08, 0.25, 0.60
paid_contrib = (1-ca_share)*contrib_pack + ca_share*contrib_ca
active = 0.40
free_cost = 100*active*free_year
per100 = 100*conv*paid_contrib - free_cost
ltv = paid_contrib*(1+renew+renew**2)
print(f"\nblended paid contribution ₹{paid_contrib:.0f}; per 100 sign-ups: paid ₹{100*conv*paid_contrib:.0f} - free cost ₹{free_cost:.0f} = ₹{per100:.0f} (₹{per100/100:.0f} per sign-up, year 1)")
print(f"3-year LTV per paying user ₹{ltv:.0f}; max paid CAC at LTV:CAC 3 = ₹{ltv/3:.0f}; max CAC per sign-up = ₹{ltv/3*conv:.0f}")

# stages: name, registered users, fixed ₹/month (people, base tools, compliance), B2B seats, marketing ₹ per sign-up
stages = [("Launch", 1_000, 14_700, 0, 0), ("Early", 10_000, 38_000, 0, 10),
          ("Growth", 100_000, 3_80_000, 5_000, 30), ("Scale", 1_000_000, 12_50_000, 50_000, 40)]
print()
for n, U, fixed, seats, cac in stages:
    mau = U*active
    infra_var = 12*(mau*(free_ai_m+cat_ai_m+email_m) + max(0, mau-100_000)*supa_mau)
    paid = U*conv
    rev = paid*((1-ca_share)*net + ca_share*net2) + seats*b2b_net
    var = paid*((1-ca_share)*(net-contrib_pack) + ca_share*(net2-contrib_ca)) + infra_var + seats*b2b_cost
    mkt, yr_fixed = U*cac, 12*fixed
    print(f"{n:7} users {U:>9,} paid {paid:>7,.0f} revenue ₹{rev/1e5:6.1f}L variable ₹{var/1e5:6.1f}L "
          f"fixed ₹{yr_fixed/1e5:6.1f}L marketing ₹{mkt/1e5:6.1f}L operating profit ₹{(rev-var-yr_fixed-mkt)/1e5:6.1f}L")

# self-check: the figures quoted in docs/UNIT-ECONOMICS.md
assert round(free_year) == 14 and round(contrib_pack) == 750 and round(contrib_ca) == 923 and round(ltv) == 1555
