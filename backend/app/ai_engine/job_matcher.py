from collections import Counter
import math
import re
from typing import Any, Dict, List, Optional

try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    _HAS_SKLEARN = True
except (ImportError, OSError):
    _HAS_SKLEARN = False

from app.ai_engine.skill_extractor import (
    ENGLISH_STOP_WORDS,
    extract_keywords_from_job_description,
    extract_skills_from_text,
    get_skill_category,
    normalize_skill_name,
)


def _pure_python_tfidf_cosine(doc1: str, doc2: str) -> float:
    """Compute 1-2 gram TF-IDF cosine similarity without C/Fortran scipy DLLs."""
    def tokenize_ngrams(text: str) -> List[str]:
        tokens = [
            t for t in re.findall(r"[a-zA-Z0-9+#.-]+", text.lower())
            if len(t) > 1 and t not in ENGLISH_STOP_WORDS
        ]
        bigrams = [f"{tokens[i]} {tokens[i + 1]}" for i in range(len(tokens) - 1)]
        return tokens + bigrams

    t1 = tokenize_ngrams(doc1)
    t2 = tokenize_ngrams(doc2)
    if not t1 or not t2:
        return 0.0

    c1, c2 = Counter(t1), Counter(t2)
    vocab = set(c1) | set(c2)
    n_docs = 2
    vec1: Dict[str, float] = {}
    vec2: Dict[str, float] = {}
    for term in vocab:
        df = (1 if term in c1 else 0) + (1 if term in c2 else 0)
        idf = math.log((1 + n_docs) / (1 + df)) + 1.0
        if term in c1:
            vec1[term] = c1[term] * idf
        if term in c2:
            vec2[term] = c2[term] * idf

    dot = sum(vec1.get(k, 0.0) * vec2.get(k, 0.0) for k in vec1)
    norm1 = math.sqrt(sum(v * v for v in vec1.values()))
    norm2 = math.sqrt(sum(v * v for v in vec2.values()))
    if norm1 == 0.0 or norm2 == 0.0:
        return 0.0
    sim = dot / (norm1 * norm2)
    return round(min(100.0, max(0.0, sim * 100.0)), 2)


def compute_tfidf_similarity(resume_text: str, target_text: str) -> float:
    """Compute TF-IDF cosine similarity (0-100) between resume text and target job text."""
    if not resume_text.strip() or not target_text.strip():
        return 0.0

    if not _HAS_SKLEARN:
        return _pure_python_tfidf_cosine(resume_text, target_text)

    try:
        vectorizer = TfidfVectorizer(
            stop_words="english",
            ngram_range=(1, 2),
            max_features=2000,
        )
        matrix = vectorizer.fit_transform([resume_text, target_text])
        sim = float(cosine_similarity(matrix[0:1], matrix[1:2])[0][0])
        return round(min(100.0, max(0.0, sim * 100.0)), 2)
    except ValueError:
        return 0.0


def match_resume_to_job(
    resume_text: str,
    target_role_title: str,
    required_skills: List[str],
    preferred_skills: List[str],
    role_keywords: List[str],
    job_description_text: Optional[str] = None,
) -> Dict[str, Any]:
    """Compare resume text against role requirements and optional job description."""
    resume_skills_data = extract_skills_from_text(resume_text)
    resume_skills_lower = {s.lower() for s in resume_skills_data["all"]}
    resume_text_lower = resume_text.lower()

    # Merge role keywords with job description keywords if provided
    jd_keywords: List[str] = []
    jd_skills: List[str] = []
    if job_description_text and job_description_text.strip():
        jd_keywords = extract_keywords_from_job_description(job_description_text, limit=25)
        jd_skills = extract_skills_from_text(job_description_text)["technical"]

    combined_required: List[str] = []
    seen_req = set()
    for s in list(required_skills) + list(jd_skills):
        norm = normalize_skill_name(s)
        if norm.lower() not in seen_req:
            combined_required.append(norm)
            seen_req.add(norm.lower())

    combined_preferred: List[str] = []
    for s in preferred_skills:
        norm = normalize_skill_name(s)
        if norm.lower() not in seen_req:
            combined_preferred.append(norm)
            seen_req.add(norm.lower())

    combined_keywords: List[str] = []
    seen_kw = set()
    for kw in list(role_keywords) + list(jd_keywords) + combined_required:
        k_clean = kw.strip()
        if k_clean and k_clean.lower() not in seen_kw:
            combined_keywords.append(k_clean)
            seen_kw.add(k_clean.lower())

    matched_keywords: List[str] = []
    missing_keywords: List[str] = []
    for kw in combined_keywords:
        if kw.lower() in resume_skills_lower or kw.lower() in resume_text_lower:
            matched_keywords.append(kw)
        else:
            missing_keywords.append(kw)

    skill_items: List[Dict[str, str]] = []
    matched_tech_count = 0

    for skill in combined_required:
        is_present = skill.lower() in resume_skills_lower or skill.lower() in resume_text_lower
        if is_present:
            matched_tech_count += 1
            skill_items.append({
                "name": skill,
                "category": get_skill_category(skill),
                "status": "matched",
                "priority": "high",
            })
        else:
            skill_items.append({
                "name": skill,
                "category": get_skill_category(skill),
                "status": "missing",
                "priority": "high",
            })

    for skill in combined_preferred:
        is_present = skill.lower() in resume_skills_lower or skill.lower() in resume_text_lower
        if is_present:
            matched_tech_count += 1
            skill_items.append({
                "name": skill,
                "category": get_skill_category(skill),
                "status": "matched",
                "priority": "medium",
            })
        else:
            skill_items.append({
                "name": skill,
                "category": get_skill_category(skill),
                "status": "recommended",
                "priority": "medium",
            })

    # Also include extra detected resume skills not explicitly listed in role requirements
    listed_lower = {item["name"].lower() for item in skill_items}
    for extra in resume_skills_data["technical"]:
        if extra.lower() not in listed_lower:
            skill_items.append({
                "name": extra,
                "category": get_skill_category(extra),
                "status": "matched",
                "priority": "low",
            })

    reference_text = job_description_text.strip() if job_description_text and job_description_text.strip() else (
        f"{target_role_title} " + " ".join(combined_required + combined_preferred + combined_keywords)
    )
    tfidf_similarity = compute_tfidf_similarity(resume_text, reference_text)

    required_matched = sum(
        1 for item in skill_items if item["status"] == "matched" and item["priority"] == "high"
    )
    required_total = max(len(combined_required), 1)
    required_match_ratio = required_matched / required_total

    return {
        "tfidf_similarity": tfidf_similarity,
        "matched_keywords": matched_keywords,
        "missing_keywords": missing_keywords,
        "all_target_keywords": combined_keywords,
        "skill_items": skill_items,
        "required_match_ratio": required_match_ratio,
        "matched_tech_count": matched_tech_count,
        "resume_skills_data": resume_skills_data,
    }
