import re
from typing import Dict, List, Set, Tuple

try:
    from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS
except (ImportError, OSError):
    ENGLISH_STOP_WORDS = frozenset({
        "a", "about", "above", "after", "again", "against", "all", "am", "an", "and",
        "any", "are", "as", "at", "be", "because", "been", "before", "being", "below",
        "between", "both", "but", "by", "can", "could", "did", "do", "does", "doing",
        "down", "during", "each", "few", "for", "from", "further", "had", "has", "have",
        "having", "he", "her", "here", "hers", "herself", "him", "himself", "his", "how",
        "i", "if", "in", "into", "is", "it", "its", "itself", "just", "me", "more",
        "most", "my", "myself", "no", "nor", "not", "now", "of", "off", "on", "once",
        "only", "or", "other", "our", "ours", "ourselves", "out", "over", "own", "same",
        "she", "should", "so", "some", "such", "than", "that", "the", "their", "theirs",
        "them", "themselves", "then", "there", "these", "they", "this", "those", "through",
        "to", "too", "under", "until", "up", "very", "was", "we", "were", "what", "when",
        "where", "which", "while", "who", "whom", "why", "will", "with", "would", "you",
        "your", "yours", "yourself", "yourselves",
    })


# Curated skill taxonomy with canonical names and category tags
SKILL_CATALOG: Dict[str, str] = {
    # Languages
    "Python": "technical",
    "Java": "technical",
    "JavaScript": "technical",
    "TypeScript": "technical",
    "C++": "technical",
    "C#": "technical",
    "Go": "technical",
    "Rust": "technical",
    "SQL": "technical",
    "HTML": "technical",
    "CSS": "technical",
    "PHP": "technical",
    "R": "technical",
    "Bash": "technical",
    # Backend & Frameworks
    "FastAPI": "framework",
    "Django": "framework",
    "Flask": "framework",
    "Spring Boot": "framework",
    "Spring": "framework",
    "Node.js": "framework",
    "Express.js": "framework",
    "ASP.NET": "framework",
    "REST APIs": "technical",
    "GraphQL": "technical",
    "Microservices": "technical",
    # Frontend
    "React": "framework",
    "Next.js": "framework",
    "Angular": "framework",
    "Vue.js": "framework",
    "Redux": "framework",
    "Bootstrap": "framework",
    "Tailwind CSS": "framework",
    "Vite": "tool",
    # Databases
    "MySQL": "database",
    "PostgreSQL": "database",
    "MongoDB": "database",
    "SQLite": "database",
    "Redis": "database",
    "Oracle": "database",
    "SQLAlchemy": "framework",
    "Hibernate": "framework",
    # Data & AI/ML
    "Pandas": "framework",
    "NumPy": "framework",
    "Scikit-learn": "framework",
    "TensorFlow": "framework",
    "PyTorch": "framework",
    "NLP": "technical",
    "Machine Learning": "technical",
    "Deep Learning": "technical",
    "Data Analysis": "technical",
    "Data Visualization": "technical",
    "Power BI": "tool",
    "Tableau": "tool",
    "Excel": "tool",
    "Statistics": "technical",
    # DevOps & Cloud & Tools
    "Git": "tool",
    "GitHub": "tool",
    "Docker": "tool",
    "Kubernetes": "tool",
    "AWS": "cloud",
    "Azure": "cloud",
    "GCP": "cloud",
    "CI/CD": "technical",
    "Linux": "tool",
    "Postman": "tool",
    "Swagger": "tool",
    "Pytest": "tool",
    "JUnit": "tool",
    "Maven": "tool",
    "Gradle": "tool",
    "JWT": "technical",
    "OAuth2": "technical",
    "Unit Testing": "technical",
    "Agile": "methodology",
    "Scrum": "methodology",
    "System Design": "technical",
    "Data Structures": "technical",
    "Algorithms": "technical",
    "OOP": "technical",
    # Soft Skills
    "Communication": "soft",
    "Problem Solving": "soft",
    "Teamwork": "soft",
    "Leadership": "soft",
    "Time Management": "soft",
    "Analytical Thinking": "soft",
    "Adaptability": "soft",
    "Collaboration": "soft",
    "Presentation": "soft",
    "Critical Thinking": "soft",
}

SKILL_ALIASES: Dict[str, str] = {
    "py": "Python",
    "js": "JavaScript",
    "ts": "TypeScript",
    "reactjs": "React",
    "react.js": "React",
    "nodejs": "Node.js",
    "node": "Node.js",
    "expressjs": "Express.js",
    "express": "Express.js",
    "nextjs": "Next.js",
    "vuejs": "Vue.js",
    "postgres": "PostgreSQL",
    "mongo": "MongoDB",
    "sklearn": "Scikit-learn",
    "scikit learn": "Scikit-learn",
    "rest api": "REST APIs",
    "restful api": "REST APIs",
    "restful apis": "REST APIs",
    "restful": "REST APIs",
    "ml": "Machine Learning",
    "dl": "Deep Learning",
    "natural language processing": "NLP",
    "html5": "HTML",
    "css3": "CSS",
    "bootstrap 5": "Bootstrap",
    "tailwind": "Tailwind CSS",
    "object oriented programming": "OOP",
    "dsa": "Data Structures",
    "amazon web services": "AWS",
    "google cloud": "GCP",
    "continuous integration": "CI/CD",
    "openapi": "Swagger",
    "ms excel": "Excel",
    "powerbi": "Power BI",
    "problem-solving": "Problem Solving",
    "team work": "Teamwork",
    "team player": "Teamwork",
}


def normalize_skill_name(raw: str) -> str:
    cleaned = re.sub(r"\s+", " ", raw.strip())
    lowered = cleaned.lower()
    if lowered in SKILL_ALIASES:
        return SKILL_ALIASES[lowered]
    for canonical in SKILL_CATALOG:
        if canonical.lower() == lowered:
            return canonical
    return cleaned


def _compile_pattern(term: str) -> re.Pattern:
    escaped = re.escape(term.lower())
    # Handle C++ / C# / Node.js cleanly at boundaries
    return re.compile(rf"(?<![a-z0-9]){escaped}(?![a-z0-9])", re.IGNORECASE)


def extract_skills_from_text(text: str) -> Dict[str, List[str]]:
    """Extract matched canonical technical and soft skills from text."""
    lowered = text.lower()
    found: Set[str] = set()

    for canonical in SKILL_CATALOG:
        if _compile_pattern(canonical).search(lowered):
            found.add(canonical)

    for alias, canonical in SKILL_ALIASES.items():
        if _compile_pattern(alias).search(lowered):
            found.add(canonical)

    technical: List[str] = []
    soft: List[str] = []
    for skill in sorted(found):
        category = SKILL_CATALOG.get(skill, "technical")
        if category == "soft":
            soft.append(skill)
        else:
            technical.append(skill)

    return {
        "all": sorted(found),
        "technical": technical,
        "soft": soft,
    }


def extract_keywords_from_job_description(text: str, limit: int = 25) -> List[str]:
    """Extract domain skills and high-signal keywords from a job description."""
    skill_data = extract_skills_from_text(text)
    keywords = list(skill_data["technical"])

    tokens = re.findall(r"[a-zA-Z][a-zA-Z0-9+#.-]{2,}", text.lower())
    freq: Dict[str, int] = {}
    custom_stop = set(ENGLISH_STOP_WORDS) | {
        "experience", "work", "working", "team", "role", "job", "candidate",
        "responsibilities", "requirements", "required", "preferred", "strong",
        "good", "knowledge", "using", "skills", "ability", "years", "year",
        "must", "will", "looking", "build", "develop", "developing", "software",
        "application", "applications", "solutions",
    }

    for tok in tokens:
        tok_clean = tok.strip(".-")
        if len(tok_clean) < 3 or tok_clean in custom_stop:
            continue
        freq[tok_clean] = freq.get(tok_clean, 0) + 1

    ranked = sorted(freq.items(), key=lambda kv: (-kv[1], kv[0]))
    existing_lower = {k.lower() for k in keywords}
    for word, _ in ranked:
        if len(keywords) >= limit:
            break
        if word not in existing_lower:
            keywords.append(word)
            existing_lower.add(word)

    return keywords[:limit]


def get_skill_category(skill_name: str) -> str:
    canonical = normalize_skill_name(skill_name)
    return SKILL_CATALOG.get(canonical, "technical")
