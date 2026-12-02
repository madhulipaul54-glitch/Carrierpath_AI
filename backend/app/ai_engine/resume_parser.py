import re
from typing import Any, Dict, List

from app.ai_engine.skill_extractor import extract_skills_from_text


SECTION_HEADERS = {
    "summary": [
        "professional summary", "summary", "profile summary", "executive summary", "about me", "profile"
    ],
    "objective": ["career objective", "objective", "professional objective"],
    "technical_skills": [
        "technical skills", "skills", "core competencies", "technologies", "tech stack", "tools & technologies"
    ],
    "soft_skills": ["soft skills", "interpersonal skills", "personal skills", "strengths"],
    "work_experience": [
        "work experience", "professional experience", "experience", "employment history", "career history"
    ],
    "internship": ["internship", "internships", "internship experience", "industrial training"],
    "projects": ["projects", "academic projects", "personal projects", "key projects", "project experience"],
    "education": ["education", "academic background", "qualifications", "academic qualifications"],
    "certifications": ["certifications", "certificates", "licenses & certifications", "courses"],
    "achievements": ["achievements", "accomplishments", "awards", "honors", "awards & achievements"],
}


ACTION_VERBS = {
    "developed", "built", "designed", "implemented", "created", "engineered", "architected",
    "optimized", "improved", "automated", "deployed", "integrated", "analyzed", "led",
    "managed", "collaborated", "tested", "reduced", "increased", "delivered", "streamlined",
}


def _split_lines(text: str) -> List[str]:
    return [line.strip() for line in text.splitlines() if line.strip()]


def _extract_section_blocks(lines: List[str]) -> Dict[str, List[str]]:
    """Segment resume lines into known sections by matching header lines."""
    header_lookup: Dict[str, str] = {}
    for sec_key, aliases in SECTION_HEADERS.items():
        for alias in aliases:
            header_lookup[alias.lower()] = sec_key

    blocks: Dict[str, List[str]] = {key: [] for key in SECTION_HEADERS}
    current_section: str = "header"

    for line in lines:
        normalized = re.sub(r"[:\-–—|_]+$", "", line).strip().lower()
        if len(normalized) <= 45 and normalized in header_lookup:
            current_section = header_lookup[normalized]
            continue
        if current_section in blocks:
            blocks[current_section].append(line)

    return blocks


def _evaluate_contact(text: str) -> Dict[str, Any]:
    emails = re.findall(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", text)
    phones = re.findall(r"(?:\+?\d{1,3}[\s-]?)?(?:\(?\d{3,5}\)?[\s-]?)?\d{3,5}[\s-]?\d{4}", text)
    linkedin = re.findall(r"(?:https?://)?(?:www\.)?linkedin\.com/in/[A-Za-z0-9_-]+", text, re.IGNORECASE)
    github = re.findall(r"(?:https?://)?(?:www\.)?github\.com/[A-Za-z0-9_-]+", text, re.IGNORECASE)

    detected: List[str] = []
    missing: List[str] = []
    score = 0

    if emails:
        detected.append(f"Email: {emails[0]}")
        score += 35
    else:
        missing.append("Professional email address")

    if phones:
        detected.append(f"Phone: {phones[0].strip()}")
        score += 30
    else:
        missing.append("Phone number")

    if linkedin:
        detected.append(f"LinkedIn: {linkedin[0]}")
        score += 20
    else:
        missing.append("LinkedIn profile URL")

    if github:
        detected.append(f"GitHub: {github[0]}")
        score += 15
    else:
        missing.append("GitHub or portfolio link")

    status = "Present" if score >= 65 else ("Partial" if score > 0 else "Missing")
    suggestions = [f"Add your {item.lower()} at the top of your resume." for item in missing]

    return {
        "section_key": "contact_information",
        "section_name": "Contact Information",
        "status": status,
        "score": float(score),
        "detected_content": detected,
        "missing_information": missing,
        "job_role_relevance": "Essential for recruiters and ATS contact parsing.",
        "improvement_suggestions": suggestions or ["Contact details are well-formatted and complete."],
    }


def _evaluate_text_section(
    key: str,
    name: str,
    lines: List[str],
    role_relevance: str,
    min_words: int,
    missing_hint: str,
    suggestion_if_missing: str,
    suggestion_if_weak: str,
) -> Dict[str, Any]:
    joined = " ".join(lines)
    words = len(joined.split())

    if words == 0:
        return {
            "section_key": key,
            "section_name": name,
            "status": "Missing",
            "score": 0.0,
            "detected_content": [],
            "missing_information": [missing_hint],
            "job_role_relevance": role_relevance,
            "improvement_suggestions": [suggestion_if_missing],
        }

    preview = lines[:4]
    if words < min_words:
        return {
            "section_key": key,
            "section_name": name,
            "status": "Partial",
            "score": 58.0,
            "detected_content": preview,
            "missing_information": ["Needs deeper detail and measurable outcomes"],
            "job_role_relevance": role_relevance,
            "improvement_suggestions": [suggestion_if_weak],
        }

    return {
        "section_key": key,
        "section_name": name,
        "status": "Present",
        "score": 92.0,
        "detected_content": preview,
        "missing_information": [],
        "job_role_relevance": role_relevance,
        "improvement_suggestions": [f"{name} section is clearly structured and informative."],
    }


def parse_resume_sections(
    text: str,
    target_role_title: str,
    role_keywords: List[str],
    matched_keywords: List[str],
    missing_keywords: List[str],
) -> Dict[str, Any]:
    """Analyze all 14 standard resume sections and return structured evaluation."""
    lines = _split_lines(text)
    blocks = _extract_section_blocks(lines)
    skill_data = extract_skills_from_text(text)
    lowered = text.lower()
    word_count = len(text.split())

    sections: List[Dict[str, Any]] = []

    # 1. Contact Information
    sections.append(_evaluate_contact(text))

    # 2. Professional Summary
    sections.append(
        _evaluate_text_section(
            key="professional_summary",
            name="Professional Summary",
            lines=blocks["summary"],
            role_relevance=f"Quickly communicates your fit for {target_role_title}.",
            min_words=18,
            missing_hint="2-4 sentence professional summary tailored to the target role",
            suggestion_if_missing=f"Add a concise Professional Summary highlighting your core strengths for {target_role_title}.",
            suggestion_if_weak="Expand your summary with 2-3 impactful sentences mentioning core tools and outcomes.",
        )
    )

    # 3. Career Objective
    obj_lines = blocks["objective"]
    sections.append(
        _evaluate_text_section(
            key="career_objective",
            name="Career Objective",
            lines=obj_lines,
            role_relevance="Helpful for freshers/entry-level candidates to state role alignment.",
            min_words=12,
            missing_hint="Targeted career objective (optional if Professional Summary is present)",
            suggestion_if_missing="Consider adding a Career Objective if you are a fresher, or keep a strong Professional Summary.",
            suggestion_if_weak="Tailor your Career Objective explicitly toward the target role and value you bring.",
        )
    )

    # 4. Technical Skills
    tech_skills = skill_data["technical"]
    tech_score = min(100.0, len(tech_skills) * 10.0) if tech_skills else 0.0
    if blocks["technical_skills"] and tech_score < 40 and tech_skills:
        tech_score = 45.0
    tech_status = "Present" if tech_score >= 60 else ("Partial" if tech_score > 0 else "Missing")
    sections.append({
        "section_key": "technical_skills",
        "section_name": "Technical Skills",
        "status": tech_status,
        "score": round(tech_score, 1),
        "detected_content": tech_skills[:15] or blocks["technical_skills"][:5],
        "missing_information": (
            ["Core technical skills section or recognizable tech keywords"]
            if not tech_skills
            else []
        ),
        "job_role_relevance": f"Critical for {target_role_title} ATS screening and skill matching.",
        "improvement_suggestions": (
            ["Group technical skills into clear categories (Languages, Frameworks, Databases, Tools)."]
            if len(tech_skills) < 6
            else ["Strong technical skill inventory detected."]
        ),
    })

    # 5. Soft Skills
    soft_skills = skill_data["soft"]
    soft_lines = blocks["soft_skills"]
    soft_score = min(100.0, len(soft_skills) * 20.0 + (20.0 if soft_lines else 0.0))
    soft_status = "Present" if soft_score >= 60 else ("Partial" if soft_score > 0 else "Missing")
    sections.append({
        "section_key": "soft_skills",
        "section_name": "Soft Skills",
        "status": soft_status,
        "score": round(soft_score, 1),
        "detected_content": soft_skills or soft_lines[:4],
        "missing_information": ["Communication, teamwork, leadership, or problem-solving traits"] if not soft_skills and not soft_lines else [],
        "job_role_relevance": "Demonstrates collaboration, ownership, and workplace readiness.",
        "improvement_suggestions": (
            ["Demonstrate soft skills like collaboration, communication, and problem solving within project bullets."]
            if soft_score < 60
            else ["Good balance of interpersonal and soft skills detected."]
        ),
    })

    # 6. Work Experience
    exp_lines = blocks["work_experience"]
    has_exp_keywords = any(k in lowered for k in ["software engineer", "developer", "analyst", "worked at", "experience"])
    exp_score = 90.0 if len(" ".join(exp_lines).split()) >= 25 else (55.0 if exp_lines or has_exp_keywords else 0.0)
    sections.append({
        "section_key": "work_experience",
        "section_name": "Work Experience",
        "status": "Present" if exp_score >= 70 else ("Partial" if exp_score > 0 else "Missing"),
        "score": exp_score,
        "detected_content": exp_lines[:5],
        "missing_information": [] if exp_score >= 70 else ["Detailed work roles with dates, responsibilities, and quantified impact"],
        "job_role_relevance": f"Shows practical industry experience aligned with {target_role_title}.",
        "improvement_suggestions": (
            ["Add work experience or freelance/open-source contributions with measurable metrics (e.g., improved speed by 30%)."]
            if exp_score < 70
            else ["Use strong action verbs and measurable KPIs for every role."]
        ),
    })

    # 7. Internship Experience
    intern_lines = blocks["internship"]
    has_intern_mention = "intern" in lowered
    intern_score = 90.0 if len(" ".join(intern_lines).split()) >= 15 else (60.0 if has_intern_mention else 0.0)
    sections.append({
        "section_key": "internship_experience",
        "section_name": "Internship Experience",
        "status": "Present" if intern_score >= 70 else ("Partial" if intern_score > 0 else "Missing"),
        "score": intern_score,
        "detected_content": intern_lines[:4] or (["Internship mention found in resume text"] if has_intern_mention else []),
        "missing_information": [] if intern_score > 0 else ["Dedicated internship or industrial training experience"],
        "job_role_relevance": "Strong differentiator for freshers and early-career candidates.",
        "improvement_suggestions": (
            ["Highlight relevant internships, training programs, or practical capstone work."]
            if intern_score < 70
            else ["Internship experience is clearly highlighted."]
        ),
    })

    # 8. Projects
    proj_lines = blocks["projects"]
    has_proj_mention = "project" in lowered or "github.com" in lowered
    proj_words = len(" ".join(proj_lines).split())
    proj_score = 92.0 if proj_words >= 30 else (60.0 if proj_lines or has_proj_mention else 0.0)
    sections.append({
        "section_key": "projects",
        "section_name": "Projects",
        "status": "Present" if proj_score >= 75 else ("Partial" if proj_score > 0 else "Missing"),
        "score": proj_score,
        "detected_content": proj_lines[:6] or (["Project references detected in text"] if has_proj_mention else []),
        "missing_information": [] if proj_score >= 75 else ["2-3 hands-on projects with tech stack, architecture, and outcomes"],
        "job_role_relevance": f"Proves applied hands-on capability for {target_role_title}.",
        "improvement_suggestions": (
            [f"Add 2-3 {target_role_title} projects detailing tools used, problem solved, and measurable results."]
            if proj_score < 75
            else ["Include live demo or GitHub links alongside project descriptions."]
        ),
    })

    # 9. Education
    edu_lines = blocks["education"]
    edu_terms = ["b.tech", "b.e", "b.sc", "bca", "mca", "m.tech", "bachelor", "master", "university", "college", "degree", "gpa", "cgpa"]
    edu_hits = [t for t in edu_terms if t in lowered]
    edu_score = 92.0 if edu_lines and edu_hits else (68.0 if edu_lines or edu_hits else 0.0)
    sections.append({
        "section_key": "education",
        "section_name": "Education",
        "status": "Present" if edu_score >= 75 else ("Partial" if edu_score > 0 else "Missing"),
        "score": edu_score,
        "detected_content": edu_lines[:4] or ([f"Detected degree/education indicators: {', '.join(edu_hits[:4])}"] if edu_hits else []),
        "missing_information": [] if edu_score >= 75 else ["Degree name, institution, graduation year, and GPA/CGPA"],
        "job_role_relevance": "Verifies foundational academic eligibility.",
        "improvement_suggestions": (
            ["Add your degree, university/college name, graduation year, and relevant coursework."]
            if edu_score < 75
            else ["Education section covers key academic details."]
        ),
    })

    # 10. Certifications
    cert_lines = blocks["certifications"]
    has_cert_word = any(k in lowered for k in ["certified", "certification", "coursera", "udemy", "aws certified"])
    cert_score = 90.0 if cert_lines else (60.0 if has_cert_word else 0.0)
    sections.append({
        "section_key": "certifications",
        "section_name": "Certifications",
        "status": "Present" if cert_score >= 75 else ("Partial" if cert_score > 0 else "Missing"),
        "score": cert_score,
        "detected_content": cert_lines[:4],
        "missing_information": [] if cert_score > 0 else ["Relevant industry or platform certifications"],
        "job_role_relevance": "Validates continuous learning and domain specialization.",
        "improvement_suggestions": (
            [f"Consider adding verified certifications relevant to {target_role_title}."]
            if cert_score < 70
            else ["Certifications strengthen candidate credibility."]
        ),
    })

    # 11. Achievements
    ach_lines = blocks["achievements"]
    has_metrics = bool(re.findall(r"\b\d+%|\b\d+x\b|\baward|\bhackathon|\bwinner|\brank\b", lowered))
    ach_score = 90.0 if ach_lines else (65.0 if has_metrics else 0.0)
    sections.append({
        "section_key": "achievements",
        "section_name": "Achievements",
        "status": "Present" if ach_score >= 75 else ("Partial" if ach_score > 0 else "Missing"),
        "score": ach_score,
        "detected_content": ach_lines[:4] or (["Quantified impact or awards detected in resume text"] if has_metrics else []),
        "missing_information": [] if ach_score >= 75 else ["Quantifiable achievements, awards, or hackathon rankings"],
        "job_role_relevance": "Differentiates high-performing applicants from standard resumes.",
        "improvement_suggestions": (
            ["Include measurable accomplishments (e.g., 'Reduced API latency by 40%', hackathon wins, scholarships)."]
            if ach_score < 75
            else ["Quantifiable achievements are effectively highlighted."]
        ),
    })

    # 12. Keywords
    total_role_kw = max(len(role_keywords), 1)
    kw_ratio = len(matched_keywords) / total_role_kw
    kw_score = round(min(100.0, kw_ratio * 100.0), 1)
    sections.append({
        "section_key": "keywords",
        "section_name": "Keywords",
        "status": "Present" if kw_score >= 65 else ("Partial" if kw_score >= 30 else "Missing"),
        "score": kw_score,
        "detected_content": matched_keywords[:12],
        "missing_information": missing_keywords[:10],
        "job_role_relevance": f"Direct ATS keyword alignment with {target_role_title}.",
        "improvement_suggestions": (
            [f"Naturally incorporate missing role keywords: {', '.join(missing_keywords[:5])}."]
            if missing_keywords
            else ["Excellent keyword coverage for the target role."]
        ),
    })

    # 13. Formatting
    bullet_lines = [ln for ln in lines if ln.startswith(("-", "*", "•", "▪"))]
    has_good_length = 180 <= word_count <= 1100
    fmt_score = 40.0
    fmt_notes: List[str] = []
    fmt_missing: List[str] = []
    if bullet_lines:
        fmt_score += 30.0
        fmt_notes.append(f"Bullet-point structure detected ({len(bullet_lines)} bullets)")
    else:
        fmt_missing.append("Consistent bullet points for readability")
    if has_good_length:
        fmt_score += 30.0
        fmt_notes.append(f"Appropriate resume word count ({word_count} words)")
    else:
        fmt_missing.append(f"Optimal word count (current: {word_count} words; recommended: 250-850 words)")

    sections.append({
        "section_key": "formatting",
        "section_name": "Formatting",
        "status": "Present" if fmt_score >= 75 else "Partial",
        "score": fmt_score,
        "detected_content": fmt_notes,
        "missing_information": fmt_missing,
        "job_role_relevance": "Clean structure ensures both ATS parsers and hiring managers scan smoothly.",
        "improvement_suggestions": (
            ["Use clean bullet points, clear section headings, and avoid multi-column tables or graphics."]
            if fmt_score < 80
            else ["Resume formatting and length are well balanced."]
        ),
    })

    # 14. Grammar and Readability
    words = re.findall(r"\b[a-zA-Z]+\b", text)
    sentences = [s.strip() for s in re.split(r"[.!?\n]+", text) if len(s.strip().split()) >= 3]
    avg_sentence_len = len(words) / max(len(sentences), 1)
    action_hits = [v for v in ACTION_VERBS if re.search(rf"\b{v}\b", lowered)]
    repeated_spaces = bool(re.search(r" {4,}", text))

    grammar_score = 55.0
    if 6 <= avg_sentence_len <= 24:
        grammar_score += 20.0
    if len(action_hits) >= 3:
        grammar_score += 20.0
    elif action_hits:
        grammar_score += 10.0
    if not repeated_spaces:
        grammar_score += 5.0
    grammar_score = min(100.0, grammar_score)

    grammar_notes = [
        f"Strong action verbs detected: {', '.join(action_hits[:6])}" if action_hits else "Few strong action verbs detected",
        f"Average phrase/sentence length: {avg_sentence_len:.1f} words",
    ]
    grammar_missing = [] if len(action_hits) >= 3 else ["More impact-driven action verbs (Built, Designed, Optimized, Led)"]

    sections.append({
        "section_key": "grammar_readability",
        "section_name": "Grammar and Readability",
        "status": "Present" if grammar_score >= 75 else "Partial",
        "score": round(grammar_score, 1),
        "detected_content": grammar_notes,
        "missing_information": grammar_missing,
        "job_role_relevance": "Clear, concise, action-oriented language improves recruiter engagement.",
        "improvement_suggestions": (
            ["Start bullet points with strong past/present action verbs and keep bullets concise (1-2 lines)."]
            if grammar_score < 80
            else ["Readability and action-verb usage look solid."]
        ),
    })

    return {
        "sections": sections,
        "word_count": word_count,
        "technical_skills": tech_skills,
        "soft_skills": soft_skills,
        "has_experience": exp_score >= 55 or intern_score >= 60,
        "has_projects": proj_score >= 60,
        "has_education": edu_score >= 65,
    }
