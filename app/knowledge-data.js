// Shared MoneyTrail RAG corpus. Update this file when official references are reviewed.
const MONEYTRAIL_KB = Object.freeze({
  "version": "2026-12",
  "documents": [
    {
      "id": 0,
      "title": "Budgeting: the 50/30/20 idea",
      "kw": "budget plan monthly kharch bachat save needs wants",
      "text": "A simple starting budget splits take-home pay into about 50% needs (rent, food, bills, EMIs), 30% wants and 20% savings and debt repayment. It is a rule of thumb, not a law: high rent or loans change the split. Tracking spending by category for 2-3 months shows what your real split is.",
      "src": "SEBI investor education",
      "url": "https://investor.sebi.gov.in/"
    },
    {
      "id": 1,
      "title": "Emergency fund",
      "kw": "emergency fund rainy day job loss buffer liquid",
      "text": "An emergency fund covers about 3 to 6 months of essential expenses, kept somewhere safe and easy to withdraw (a savings account, sweep FD or liquid fund). Build it before taking investment risk. Health insurance protects the fund from large hospital bills.",
      "src": "SEBI investor education",
      "url": "https://investor.sebi.gov.in/"
    },
    {
      "id": 2,
      "title": "Compound interest and the rule of 72",
      "kw": "compound interest compounding rule 72 doubling grow",
      "text": "Compounding means you earn returns on earlier returns. Rough check: 72 divided by the yearly return gives the years to double money (at 8% a year, about 9 years). Starting early matters more than the amount, and fees and inflation reduce the real return.",
      "src": "RBI financial education",
      "url": "https://www.rbi.org.in/financialeducation/"
    },
    {
      "id": 3,
      "title": "Inflation and CPI",
      "kw": "inflation cpi prices mehngai purchasing power real return",
      "text": "Inflation is the rise in general prices; in India it is measured mainly by the Consumer Price Index (CPI), published monthly by MoSPI. RBI targets CPI inflation of 4% with a band of 2% to 6%. A savings return below inflation loses buying power over time.",
      "src": "MoSPI / RBI",
      "url": "https://www.mospi.gov.in/"
    },
    {
      "id": 4,
      "title": "Repo rate and the Monetary Policy Committee",
      "kw": "repo rate rbi mpc monetary policy interest rates emi loan",
      "text": "The repo rate is the rate at which RBI lends short-term money to banks. A six-member Monetary Policy Committee reviews it, usually six times a year. Most new floating-rate home and personal loans are linked to an external benchmark such as the repo rate, so a change can move EMIs. Check the current rate on RBI's site.",
      "src": "RBI",
      "url": "https://www.rbi.org.in/"
    },
    {
      "id": 5,
      "title": "Fixed deposits and deposit insurance",
      "kw": "fd fixed deposit recurring rd dicgc insurance bank safe 5 lakh",
      "text": "Bank deposits (savings, FD, RD) are insured by DICGC up to ₹5 lakh per depositor per bank, principal and interest together. FD interest is taxable as income, and banks deduct TDS when interest crosses the yearly limit. Breaking an FD early usually has a small penalty.",
      "src": "DICGC",
      "url": "https://www.dicgc.org.in/"
    },
    {
      "id": 6,
      "title": "Public Provident Fund (PPF)",
      "kw": "ppf public provident fund 15 years small savings 80c",
      "text": "PPF is a government small-savings scheme with a 15-year term, deposits from ₹500 to ₹1.5 lakh a year, and tax-free interest and maturity. The rate is set by the government every quarter. Deposits count for the 80C deduction only in the old tax regime.",
      "src": "National Savings Institute",
      "url": "https://www.nsiindia.gov.in/"
    },
    {
      "id": 7,
      "title": "Employees' Provident Fund (EPF)",
      "kw": "epf pf provident fund uan employer retirement",
      "text": "For most salaried staff, 12% of basic pay goes to EPF and the employer adds a matching share (part goes to the pension scheme). EPFO declares the interest rate each year. Use your UAN on the EPFO portal to see the passbook; withdrawals have rules and some are taxable.",
      "src": "EPFO",
      "url": "https://www.epfindia.gov.in/"
    },
    {
      "id": 8,
      "title": "National Pension System (NPS)",
      "kw": "nps pension retirement pfrda tier 80ccd",
      "text": "NPS is a market-linked retirement scheme regulated by PFRDA, with equity, corporate bond and government bond choices. In the new tax regime, an employer's NPS contribution (up to 14% of salary) can still be deducted; the extra ₹50,000 own-contribution deduction is old regime only. Most of the money is locked until 60.",
      "src": "PFRDA",
      "url": "https://www.pfrda.org.in/"
    },
    {
      "id": 9,
      "title": "Mutual funds and SIPs",
      "kw": "mutual fund sip nav expense ratio direct regular amfi riskometer",
      "text": "A mutual fund pools money and invests it as per its scheme; its price per unit is the NAV. A SIP invests a fixed amount every month. Direct plans have lower expense ratios than regular plans. Every scheme shows a SEBI riskometer; mutual fund investments are subject to market risks, and past returns do not guarantee future returns.",
      "src": "AMFI / SEBI",
      "url": "https://www.amfiindia.com/"
    },
    {
      "id": 10,
      "title": "ELSS (tax-saving mutual funds)",
      "kw": "elss tax saving fund lock in 80c",
      "text": "ELSS funds invest mainly in shares and have a 3-year lock-in for each instalment. They qualify for the 80C deduction only in the old tax regime. Being equity, their value can fall as well as rise.",
      "src": "AMFI",
      "url": "https://www.amfiindia.com/"
    },
    {
      "id": 11,
      "title": "Tax on shares and equity funds",
      "kw": "capital gains ltcg stcg shares stocks equity tax 12.5 20 112a 111a",
      "text": "For listed shares and equity funds sold after 23 July 2024: gains on holdings up to 12 months (short-term) are taxed at 20%; longer holdings (long-term) at 12.5% on gains above ₹1.25 lakh a year. F&O and intraday trading are treated as business income and usually need a CA.",
      "src": "Income Tax Department",
      "url": "https://www.incometax.gov.in/iec/foportal/"
    },
    {
      "id": 12,
      "title": "New tax regime, tax year 2026-27",
      "kw": "new regime slab rates standard deduction rebate 87a 12 lakh cess",
      "text": "The new regime is the default. Slabs: up to ₹4 lakh nil, 4-8 lakh 5%, 8-12 lakh 10%, 12-16 lakh 15%, 16-20 lakh 20%, 20-24 lakh 25%, above 24 lakh 30%. Salaried people get a ₹75,000 standard deduction, and a rebate makes tax nil up to ₹12 lakh of taxable income (with marginal relief just above). Add 4% health and education cess. From 1 April 2026 the Income-tax Act, 2025 applies; familiar section names are used here for clarity.",
      "src": "Income Tax Department",
      "url": "https://www.incometax.gov.in/iec/foportal/"
    },
    {
      "id": 13,
      "title": "Old tax regime deductions",
      "kw": "old regime 80c 80d hra deduction 1.5 lakh health insurance",
      "text": "The old regime allows deductions such as 80C (up to ₹1.5 lakh: EPF, PPF, ELSS, life insurance, home-loan principal), 80D (health insurance, ₹25,000 for self and family, more for senior citizens) and HRA for rent. Its slabs are higher, so it helps mainly people with large deductions. Compare both regimes each year; salaried people can choose at filing.",
      "src": "Income Tax Department",
      "url": "https://www.incometax.gov.in/iec/foportal/"
    },
    {
      "id": 14,
      "title": "House rent allowance (HRA)",
      "kw": "hra rent house rent allowance landlord pan",
      "text": "HRA can be claimed only in the old regime. The exempt part is the least of: HRA received; rent paid minus 10% of salary; 50% of salary in a metro or 40% elsewhere. Keep rent receipts, and the landlord's PAN if rent is above ₹1 lakh a year.",
      "src": "Income Tax Department",
      "url": "https://www.incometax.gov.in/iec/foportal/"
    },
    {
      "id": 15,
      "title": "TDS, Form 16, AIS and Form 26AS",
      "kw": "tds form 16 ais tis 26as tax deducted salary statement",
      "text": "TDS is tax deducted before you are paid. Your employer gives Form 16 with salary and TDS. The Annual Information Statement (AIS) on the income-tax portal lists income reported about you (salary, interest, dividends, share sales); Form 26AS shows tax credits. Check both before filing and give feedback on any wrong entry on the portal.",
      "src": "Income Tax Department",
      "url": "https://www.incometax.gov.in/iec/foportal/"
    },
    {
      "id": 16,
      "title": "Advance tax",
      "kw": "advance tax installment june september december march 234b 234c",
      "text": "If tax due after TDS is ₹10,000 or more in a year, pay advance tax in instalments: 15% by 15 June, 45% by 15 September, 75% by 15 December and 100% by 15 March. Late or short payment attracts interest. Salaried people with only salary are usually covered by TDS.",
      "src": "Income Tax Department",
      "url": "https://www.incometax.gov.in/iec/foportal/"
    },
    {
      "id": 17,
      "title": "Filing the income tax return",
      "kw": "itr file return due date july e-verify belated revised",
      "text": "For individuals without an audit, the return is usually due by 31 July after the tax year ends; a belated or revised return can be filed by 31 December. After filing, e-verify within the allowed time (Aadhaar OTP, net banking or bank account EVC), or the return is not valid. Check the dates for each year on the portal.",
      "src": "Income Tax Department",
      "url": "https://www.incometax.gov.in/iec/foportal/"
    },
    {
      "id": 18,
      "title": "Interest on savings and FDs: tax",
      "kw": "savings interest 80tta 80ttb fd interest tds 50000",
      "text": "Interest from savings accounts and FDs is taxable at your slab rate. In the old regime, 80TTA allows up to ₹10,000 of savings interest (80TTB up to ₹50,000 for senior citizens on deposits). Banks deduct TDS on FD interest above the yearly limit; you can submit Form 15G/15H (Form 121 under the new Act) if your total income is below the taxable limit.",
      "src": "Income Tax Department",
      "url": "https://www.incometax.gov.in/iec/foportal/"
    },
    {
      "id": 19,
      "title": "Credit score",
      "kw": "credit score cibil experian equifax crif report 750 loan",
      "text": "A credit score (300-900) summarises how you repay loans and cards; 750 and above is generally seen as good. India has four RBI-licensed credit bureaus (TransUnion CIBIL, Experian, Equifax, CRIF High Mark), and each gives one free full report a year. Paying on time and using a small part of your card limit help the score.",
      "src": "RBI",
      "url": "https://www.rbi.org.in/"
    },
    {
      "id": 20,
      "title": "Credit cards: minimum due trap",
      "kw": "credit card minimum due interest revolving late fee",
      "text": "Paying only the minimum due avoids a late fee, but interest (often 30-45% a year) is charged on the full unpaid balance and new spends lose the interest-free period. Paying the full statement amount by the due date avoids interest. Card EMIs and cash withdrawals carry extra charges.",
      "src": "RBI",
      "url": "https://www.rbi.org.in/"
    },
    {
      "id": 21,
      "title": "Loans and EMIs",
      "kw": "emi loan home personal prepay tenure floating fixed",
      "text": "An EMI repays a loan in equal monthly parts; early EMIs are mostly interest. Floating-rate loans to individuals have no prepayment penalty under RBI rules, so part-prepaying reduces total interest. When rates fall, compare a shorter tenure with a lower EMI. Check the annual percentage rate (APR) and fees in the key fact statement.",
      "src": "RBI",
      "url": "https://www.rbi.org.in/"
    },
    {
      "id": 22,
      "title": "UPI basics and fraud safety",
      "kw": "upi pin otp fraud scam collect request qr 1930 cyber",
      "text": "UPI moves money instantly between bank accounts using a UPI ID or QR code. You need your UPI PIN only to send money, never to receive it; anyone asking for your PIN, OTP or to scan a QR \"to receive money\" is a scam. Report fraud at once on the 1930 helpline or cybercrime.gov.in and inform your bank.",
      "src": "NPCI / National Cybercrime Portal",
      "url": "https://cybercrime.gov.in/"
    },
    {
      "id": 23,
      "title": "Account Aggregator",
      "kw": "account aggregator aa consent fip fiu sahamati bank link",
      "text": "Account Aggregators are RBI-licensed companies that move your financial data, with your consent, from a bank (FIP) to a regulated user such as a lender (FIU). The AA cannot read the data, and you can see and revoke consents. Only regulated entities can receive data, so student apps like MoneyTrail use statement uploads instead.",
      "src": "Sahamati / RBI",
      "url": "https://sahamati.org.in/"
    },
    {
      "id": 24,
      "title": "GST basics",
      "kw": "gst goods services tax rates 5 18 40 indirect",
      "text": "GST is the indirect tax on most goods and services, in place since 1 July 2017. From 22 September 2025 most items fall in two main rates, 5% and 18%, with a 40% rate for a few luxury and sin goods; some essentials are exempt. GST is included in the price you pay; check the current rates on the GST portal.",
      "src": "GST Council",
      "url": "https://gstcouncil.gov.in/"
    },
    {
      "id": 25,
      "title": "GDP, fiscal deficit and the Union Budget",
      "kw": "gdp growth economy fiscal deficit budget government borrowing",
      "text": "GDP is the value of all goods and services produced in a period; growth is its yearly change, published by MoSPI. The fiscal deficit is how much the government spends beyond its income, covered by borrowing. The Union Budget, usually presented on 1 February, sets taxes and spending for the next year.",
      "src": "Union Budget",
      "url": "https://www.indiabudget.gov.in/"
    },
    {
      "id": 26,
      "title": "Interest rates and bond prices",
      "kw": "bond yield price interest rate gsec debt fund duration",
      "text": "When interest rates rise, existing bond prices fall (and the other way round), because new bonds pay more. Debt funds holding long-duration bonds move more with rates. Individuals can buy government securities directly through RBI Retail Direct.",
      "src": "RBI Retail Direct",
      "url": "https://rbiretaildirect.org.in/"
    },
    {
      "id": 27,
      "title": "Insurance basics",
      "kw": "insurance term life health irdai cover premium endowment",
      "text": "Term insurance gives a large life cover for a low premium and has no maturity payout; mixing insurance with investment (endowment, ULIP) usually gives lower cover and returns. Health insurance pays hospital bills; check room-rent limits and waiting periods. Insurers are regulated by IRDAI.",
      "src": "IRDAI",
      "url": "https://irdai.gov.in/"
    },
    {
      "id": 28,
      "title": "Diversification and risk",
      "kw": "diversification asset allocation risk return equity debt gold portfolio",
      "text": "Higher possible returns come with higher risk. Spreading money across asset types (equity, debt, gold, cash) and within them reduces the damage when one falls. Asset allocation should match how soon you need the money: money needed within 3 years is usually kept out of equity.",
      "src": "SEBI investor education",
      "url": "https://investor.sebi.gov.in/"
    },
    {
      "id": 29,
      "title": "Who can give investment advice",
      "kw": "investment advice adviser ria sebi registered stock tip finfluencer",
      "text": "In India, personalised investment advice for a fee must come from a SEBI-registered investment adviser (RIA); research analysts must also be registered. You can check registration on SEBI's website. Be careful with stock tips on social media and guaranteed-return offers.",
      "src": "SEBI",
      "url": "https://www.sebi.gov.in/"
    },
    {
      "id": 30,
      "title": "Your data rights (DPDP Act)",
      "kw": "privacy data protection dpdp consent delete personal data",
      "text": "The Digital Personal Data Protection Act, 2023 and its 2025 Rules give you the right to know how your personal data is used, to correct or erase it, and to withdraw consent. Apps must ask clear consent and protect your data. Never share bank passwords, OTPs or UPI PINs with any app.",
      "src": "MeitY",
      "url": "https://www.meity.gov.in/"
    },
    {
      "id": 31,
      "title": "Opportunity cost and time value of money",
      "kw": "opportunity cost time value money present future value",
      "text": "A rupee today is worth more than a rupee later because it can earn a return and prices rise. Opportunity cost is what you give up by choosing one use of money over another, such as paying 36% card interest instead of earning 7% in an FD.",
      "src": "RBI financial education",
      "url": "https://www.rbi.org.in/financialeducation/"
    }
  ]
});
if (typeof module !== 'undefined') module.exports = MONEYTRAIL_KB;
