"""Build cautious, source-backed filing guidance from MoneyTrail's tax results.

Part of Agent 3 (Records & Tax). Fixed code only: no AI, no internet. A form is suggested only when
the guide for that tax year has been checked against the official Income Tax Department page and
`verified_on` is filled in. Until then the user gets a checklist and the official portal, never a guess.
"""

PORTAL = "https://www.incometax.gov.in/iec/foportal/"
CHECKED_LINKS_ON = "2026-12-15"  # the portal and form FAQ links below were found on official sites this day

# Per tax year. To switch a year on: open official_url, check every rule below against it, fix any that
# differ, then set verified_on to that date. Never set verified_on without reading the official page.
VERIFIED_GUIDES = {
    "2025-26": {  # assessment year 2026-27, returns under the Income-tax Act, 1961
        "verified_on": None,
        "official_url": "https://www.incometax.gov.in/iec/foportal/help/all-topics/e-filing-services/file-itr-1-sahaj-online",
        "draft_note": "Rules below are a draft from search summaries of official pages (15 Dec 2026), not yet read on the page itself.",
        "itr1": {"max_total_income": 5_000_000, "max_ltcg_112a": 125_000, "max_agri_income": 5_000, "max_house_properties": 2},
    },
    "2026-27": {  # first tax year under the Income-tax Act, 2025
        "verified_on": None,
        "official_url": None,
        "draft_note": "The department says the new return forms for tax year 2026-27 will be notified before the filing due date.",
    },
}

# Asked only once a verified guide needs them to choose between ITR-1 and ITR-2.
ROUTE_QUESTIONS = {
    "resident": "Were you resident in India for this tax year?",
    "director_or_unlisted_shares": "Were you a company director, or did you hold unlisted shares at any time in the year?",
    "house_properties": "How many house properties do you own? (a number)",
    "agri_income": "How much agricultural income did you have? (in rupees, 0 if none)",
    "ltcg_112a": "If you sold listed shares or equity funds, what was the long-term gain? (in rupees, 0 if none)",
    "other_capital_gains": "Did you have any other capital gains (property, debt funds, short-term gains)?",
}

DOCUMENTS = [
    "Form 16 from your employer (gross salary, TDS)",
    "AIS and TIS from the e-filing portal (download after logging in)",
    "Bank interest certificates for savings and fixed deposits",
    "Proofs for any old-regime claims: rent receipts, insurance and PPF/ELSS receipts, home-loan interest certificate",
    "Your bank account details for any refund (the account must be pre-validated on the portal)",
]
BEFORE_SUBMIT = [
    "Salary and TDS in the return match Form 16 and AIS.",
    "Every interest and dividend in AIS appears in the return, or you have given feedback on AIS if it is wrong.",
    "The regime you pick is the one you meant (new regime is the default).",
    "Every deduction you claim has a proof you can show.",
    "After submitting, e-verify within 30 days, or the return does not count.",
]


def _route(guide, profile, tax_result):
    """ITR-1 or ITR-2 from the verified guide's limits. Returns (route dict, missing questions)."""
    limits = guide.get("itr1")
    if not limits:
        return None, []
    needed = ["resident", "director_or_unlisted_shares", "house_properties", "agri_income"]
    if profile.get("capital_gains"):
        needed += ["ltcg_112a", "other_capital_gains"]
    missing = [ROUTE_QUESTIONS[k] for k in needed if profile.get(k) is None]
    if missing:
        return None, missing
    income = tax_result["tax"]["taxable_income"]
    reasons = []
    if not profile["resident"]:
        reasons.append("you were not resident in India")
    if profile["director_or_unlisted_shares"]:
        reasons.append("you were a director or held unlisted shares")
    if profile["house_properties"] > limits["max_house_properties"]:
        reasons.append(f"you have more than {limits['max_house_properties']} house properties")
    if profile["agri_income"] > limits["max_agri_income"]:
        reasons.append(f"agricultural income is above Rs {limits['max_agri_income']:,}")
    if income > limits["max_total_income"]:
        reasons.append(f"total income is above Rs {limits['max_total_income']:,}")
    if profile.get("capital_gains") and (profile["other_capital_gains"] or profile["ltcg_112a"] > limits["max_ltcg_112a"]):
        reasons.append("you have capital gains beyond the small listed-share gain ITR-1 allows")
    if reasons:
        return {"route_label": "ITR-2", "eligibility_summary": "ITR-1 does not fit because " + "; ".join(reasons) + "."}, []
    return {"route_label": "ITR-1", "eligibility_summary": "Your answers and records show only income types and limits that ITR-1 allows."}, []


def build_filing_review(tax_result, profile, verified_guides=VERIFIED_GUIDES):
    statement = tax_result["statement"]

    income_found = sorted(statement.get("income", {}).keys())
    deductions_seen = sorted(statement.get("deductions_seen", {}).keys())

    # These should be asked as questions when unknown. Do not infer them
    # from bank descriptions alone.
    profile_questions = {
        "capital_gains": "Did you sell shares, property, or other investments?",
        "business_income": "Did you have business or professional income?",
        "foreign_assets_or_income": "Did you hold foreign assets or earn foreign income?",
        "fno_or_crypto": "Did you have F&O or crypto activity?",
        "other_income": "Is there any income missing from the uploaded statements or AIS?",
    }
    missing_answers = [
        question for key, question in profile_questions.items()
        if profile.get(key) is None
    ]

    unsupported = [
        key for key in (
            "business_income",
            "foreign_assets_or_income",
            "fno_or_crypto",
        )
        if profile.get(key) is True
    ]

    review = {
        "tax_year": profile.get("tax_year"),
        "income_found": income_found,
        "deductions_seen": deductions_seen,
        "unconfirmed_lines": statement.get("unconfirmed_lines", 0),
        "questions_for_user": missing_answers,
        "suggested_items_need_confirmation": True,
        "user_must_review_and_submit": True,
        "documents": DOCUMENTS,
        "before_you_submit": BEFORE_SUBMIT,
        "official_portal": PORTAL,
        "links_checked_on": CHECKED_LINKS_ON,
    }

    # If the user's situation is outside the app's supported scope,
    # don't guess a filing route.
    if unsupported:
        review["status"] = "professional_review"
        review["unsupported"] = unsupported
        review["message"] = (
            "Your answers include income or assets this version does not "
            "cover. Please consult a qualified tax professional."
        )
        return review

    # Only recommend a form when eligibility rules and filing steps have
    # been checked against official sources for the relevant tax year.
    guide = verified_guides.get(profile.get("tax_year"), {})
    if missing_answers:
        review["status"] = "need_user_answers"
        review["message"] = "Answer these questions before choosing a filing guide."
        return review

    if not guide.get("verified_on") or not guide.get("official_url"):
        review["status"] = "guide_needs_verification"
        review["message"] = (
            "I can't verify the current official filing rules yet, "
            "so I won't recommend a form."
        )
        if guide.get("draft_note"):
            review["note"] = guide["draft_note"]
        return review

    route, route_questions = _route(guide, profile, tax_result)
    if route_questions:
        review["status"] = "need_user_answers"
        review["questions_for_user"] = route_questions
        review["message"] = "A few more answers decide between ITR-1 and ITR-2."
        return review
    if route is None:
        review["status"] = "guide_needs_verification"
        review["message"] = "The verified guide has no form rules, so I won't recommend a form."
        return review

    review.update({
        "status": "guided_review",
        "possible_route": route["route_label"],
        "why": route["eligibility_summary"],
        "steps": guide.get("steps", [
            "Log in to the e-filing portal yourself.",
            f"Choose File Income Tax Return, tax year {profile.get('tax_year')}, and {route['route_label']}.",
            "Check every pre-filled figure against Form 16, AIS and your MoneyTrail review pack.",
            "Pick your regime, review the tax computed, then submit.",
            "E-verify within 30 days.",
        ]),
        "official_link": guide["official_url"],
        "source_checked_on": guide["verified_on"],
        "message": (
            "This is a guide based on the information provided, not a filed return. "
            "Review every item and submit it yourself on the official portal."
        ),
    })
    return review
