from typing import Any, Dict, List


def assess_job_readiness(
    target_role_title: str,
    ats_result: Dict[str, Any],
    match_result: Dict[str, Any],
    sections: List[Dict[str, Any]],
) -> Dict[str, Any]:
    """Determine qualitative job readiness category and transparent rationale."""
    ats_score = ats_result["ats_score"]
    tech_score = ats_result["technical_skills_score"]
    project_score = ats_result["project_relevance_score"]
    experience_score = ats_result["experience_relevance_score"]
    structure_score = ats_result["resume_structure_score"]

    readiness_score = round(
        ats_score * 0.45
        + tech_score * 0.25
        + project_score * 0.15
        + experience_score * 0.10
        + structure_score * 0.05,
        1,
    )

    if readiness_score >= 75 and tech_score >= 65:
        category = "High Potential"
    elif readiness_score >= 50:
        category = "Moderate Potential"
    else:
        category = "Low Potential"

    missing_high_skills = [
        s["name"] for s in match_result["skill_items"]
        if s["status"] == "missing" and s["priority"] == "high"
    ]
    matched_high_skills = [
        s["name"] for s in match_result["skill_items"]
        if s["status"] == "matched" and s["priority"] == "high"
    ]
    missing_sections = [
        sec["section_name"] for sec in sections if sec["status"] == "Missing"
    ]

    reasons: List[str] = [
        f"Target Role: {target_role_title} | Estimated ATS Score: {ats_score}/100 | "
        f"Technical Skill Match: {tech_score}% | Project Relevance: {project_score}%."
    ]
    if matched_high_skills:
        reasons.append(f"Strong core alignment in: {', '.join(matched_high_skills[:6])}.")
    if missing_high_skills:
        reasons.append(
            f"Key missing technical skills holding back readiness: {', '.join(missing_high_skills[:6])}."
        )
    if project_score < 60:
        reasons.append(
            "Projects section needs stronger role-specific technical depth and measurable outcomes."
        )
    if missing_sections:
        reasons.append(
            f"Missing resume sections detected: {', '.join(missing_sections[:5])}."
        )

    reasons.append(
        "Readiness categories reflect resume-to-role alignment only and do not guarantee interviews or hiring outcomes."
    )

    return {
        "readiness_score": readiness_score,
        "readiness_category": category,
        "readiness_explanation": " ".join(reasons),
    }
