from typing import Any, Dict, List


class RecommendationService:
    def generate_recommendations(
        self,
        target_role_title: str,
        sections: List[Dict[str, Any]],
        match_result: Dict[str, Any],
        ats_result: Dict[str, Any],
    ) -> List[Dict[str, str]]:
        """Generate targeted, actionable recommendations from actual analysis outputs."""
        recommendations: List[Dict[str, str]] = []
        section_map = {sec["section_key"]: sec for sec in sections}

        missing_high_skills = [
            s["name"] for s in match_result["skill_items"]
            if s["status"] == "missing" and s["priority"] == "high"
        ]
        recommended_skills = [
            s["name"] for s in match_result["skill_items"]
            if s["status"] == "recommended"
        ]

        if missing_high_skills:
            recommendations.append({
                "section_name": "Technical Skills",
                "priority": "high",
                "title": f"Add core {target_role_title} skills",
                "description": (
                    f"Your resume is missing high-priority skills expected for {target_role_title}: "
                    f"{', '.join(missing_high_skills[:6])}."
                ),
                "action_item": (
                    f"Build hands-on proficiency in {', '.join(missing_high_skills[:4])} "
                    "and showcase them in both your Skills and Projects sections."
                ),
            })

        if ats_result["missing_keywords"]:
            recommendations.append({
                "section_name": "Keywords",
                "priority": "high",
                "title": "Align resume keywords with job requirements",
                "description": (
                    f"Important role keywords missing from your resume include: "
                    f"{', '.join(ats_result['missing_keywords'][:7])}."
                ),
                "action_item": (
                    "Weave these exact technical terms naturally into your project bullets, "
                    "summary, and experience descriptions."
                ),
            })

        summary_sec = section_map.get("professional_summary", {})
        if summary_sec.get("status") != "Present":
            recommendations.append({
                "section_name": "Professional Summary",
                "priority": "high",
                "title": "Strengthen your Professional Summary",
                "description": "A tailored summary helps recruiters and ATS immediately understand your target role fit.",
                "action_item": (
                    f"Write a 2-3 sentence summary highlighting your core stack, projects, "
                    f"and readiness for {target_role_title}."
                ),
            })

        proj_sec = section_map.get("projects", {})
        if proj_sec.get("score", 0) < 75:
            recommendations.append({
                "section_name": "Projects",
                "priority": "high",
                "title": f"Add {target_role_title}-focused projects",
                "description": "Projects carry 15% of ATS weight and strongly influence interview readiness.",
                "action_item": (
                    f"Include 2-3 end-to-end {target_role_title} projects stating the problem, "
                    "architecture/tools used, GitHub link, and measurable results."
                ),
            })

        ach_sec = section_map.get("achievements", {})
        if ach_sec.get("score", 0) < 70:
            recommendations.append({
                "section_name": "Achievements",
                "priority": "medium",
                "title": "Quantify impact with measurable metrics",
                "description": "Resumes with numbers (percentages, latency improvements, user counts) stand out in shortlisting.",
                "action_item": (
                    "Add metrics to at least 3 bullet points (e.g., 'Improved query latency by 35%' or 'Built API handling 50+ endpoints')."
                ),
            })

        intern_sec = section_map.get("internship_experience", {})
        work_sec = section_map.get("work_experience", {})
        if intern_sec.get("score", 0) < 60 and work_sec.get("score", 0) < 60:
            recommendations.append({
                "section_name": "Work & Internship Experience",
                "priority": "medium",
                "title": "Highlight internships, freelance, or open-source work",
                "description": "Limited practical experience was detected under Work Experience or Internships.",
                "action_item": (
                    "Include technical internships, capstone projects, open-source PRs, or freelance deliveries with dates."
                ),
            })

        contact_sec = section_map.get("contact_information", {})
        if contact_sec.get("missing_information"):
            recommendations.append({
                "section_name": "Contact Information",
                "priority": "medium",
                "title": "Complete your professional contact header",
                "description": f"Missing contact items: {', '.join(contact_sec['missing_information'])}.",
                "action_item": "Include email, phone number, LinkedIn, and GitHub profile URLs at the top.",
            })

        if recommended_skills:
            recommendations.append({
                "section_name": "Technical Skills",
                "priority": "low",
                "title": "Learn bonus tools to stand out",
                "description": f"Preferred tools that boost competitiveness: {', '.join(recommended_skills[:5])}.",
                "action_item": f"Explore {recommended_skills[0]} or {recommended_skills[min(1, len(recommended_skills)-1)]} for your next project.",
            })

        return recommendations
