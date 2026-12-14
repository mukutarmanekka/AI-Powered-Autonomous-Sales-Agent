"""Deterministic, auditable first-pass lead qualification.

This is a transparent completeness score, not a prediction of conversion probability.
Each of the five discovery dimensions contributes 20 points when supplied.
"""
DIMENSIONS = [
    ("company", "Company identified"),
    ("team_size", "Team size identified"),
    ("budget", "Budget identified"),
    ("need", "Business need identified"),
    ("timeline", "Decision timeline identified"),
]

def qualify_lead(lead):
    evidence = []
    score = 0
    for field, label in DIMENSIONS:
        value = getattr(lead, field, None)
        complete = bool(value and str(value).strip())
        points = 20 if complete else 0
        score += points
        evidence.append({"field": field, "label": label, "provided": complete, "points": points, "value": value if complete else None})
    if lead.do_not_contact:
        status = "do_not_contact"
    elif score >= 80:
        status = "qualified"
    elif score >= 40:
        status = "nurturing"
    else:
        status = "new"
    missing = [item["label"] for item in evidence if not item["provided"]]
    return {
        "lead_id": lead.id,
        "score": score,
        "status": status,
        "score_type": "discovery_completeness_not_conversion_probability",
        "evidence": evidence,
        "missing_information": missing,
        "recommendation": (
            "Ready for sales review; confirm decision-maker and product fit."
            if status == "qualified" else
            "Continue discovery and collect the missing qualification details."
            if status == "nurturing" else
            "Begin discovery before recommending a plan."
        ) if status != "do_not_contact" else "Do not contact this lead; no follow-up should be scheduled."
    }
