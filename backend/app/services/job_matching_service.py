from typing import Any, Dict, List, Optional
from sqlalchemy.orm import Session

from app.ai_engine.job_matcher import match_resume_to_job
from app.ai_engine.skill_extractor import extract_keywords_from_job_description
from app.models.job import JobDescription, JobRole
from app.repositories.job_repository import JobRepository
from app.schemas.job import JobDescriptionCreate


DEFAULT_JOB_ROLES: List[Dict[str, Any]] = [
    {
        "slug": "python-developer",
        "title": "Python Developer",
        "category": "Backend & Software Engineering",
        "description": "Builds scalable backend APIs, data pipelines, automation, and web applications using Python ecosystems.",
        "required_skills": ["Python", "FastAPI", "Django", "SQL", "REST APIs", "Git", "MySQL"],
        "preferred_skills": ["Docker", "PostgreSQL", "Pytest", "Redis", "AWS", "Linux"],
        "keywords": ["python", "backend", "api", "orm", "sqlalchemy", "unit testing", "microservices", "json", "authentication"],
        "education_requirements": ["B.Tech", "B.E", "BCA", "MCA", "Bachelor", "Computer Science"],
        "min_experience_years": 0.0,
    },
    {
        "slug": "java-developer",
        "title": "Java Developer",
        "category": "Backend & Enterprise Engineering",
        "description": "Designs and maintains enterprise backend services and microservices using Java and Spring Boot.",
        "required_skills": ["Java", "Spring Boot", "SQL", "REST APIs", "MySQL", "Git", "OOP"],
        "preferred_skills": ["Hibernate", "Maven", "Docker", "Microservices", "JUnit", "AWS"],
        "keywords": ["java", "spring", "jpa", "microservices", "multithreading", "backend", "api", "data structures"],
        "education_requirements": ["B.Tech", "B.E", "MCA", "Bachelor", "Computer Science"],
        "min_experience_years": 0.0,
    },
    {
        "slug": "full-stack-developer",
        "title": "Full Stack Developer",
        "category": "Full Stack Engineering",
        "description": "Develops end-to-end web applications spanning modern React/JS frontends, REST APIs, and relational/NoSQL databases.",
        "required_skills": ["JavaScript", "React", "Python", "HTML", "CSS", "REST APIs", "SQL", "Git"],
        "preferred_skills": ["TypeScript", "FastAPI", "Node.js", "MySQL", "Docker", "Bootstrap", "Tailwind CSS"],
        "keywords": ["full stack", "frontend", "backend", "authentication", "jwt", "deployment", "responsive", "api"],
        "education_requirements": ["B.Tech", "B.E", "BCA", "MCA", "Bachelor", "Computer Science"],
        "min_experience_years": 0.0,
    },
    {
        "slug": "frontend-developer",
        "title": "Frontend Developer",
        "category": "Web & UI Engineering",
        "description": "Creates responsive, accessible, and high-performance user interfaces using React, JavaScript, and modern CSS.",
        "required_skills": ["HTML", "CSS", "JavaScript", "React", "Git", "REST APIs"],
        "preferred_skills": ["TypeScript", "Next.js", "Redux", "Bootstrap", "Tailwind CSS", "Vite"],
        "keywords": ["ui", "ux", "responsive", "components", "state management", "hooks", "accessibility", "frontend"],
        "education_requirements": ["B.Tech", "BCA", "B.Sc", "Bachelor", "Computer Science"],
        "min_experience_years": 0.0,
    },
    {
        "slug": "backend-developer",
        "title": "Backend Developer",
        "category": "Backend & Infrastructure",
        "description": "Architects secure server-side logic, databases, caching, and API integrations for web and mobile products.",
        "required_skills": ["Python", "SQL", "REST APIs", "MySQL", "Git", "JWT"],
        "preferred_skills": ["FastAPI", "Node.js", "PostgreSQL", "Docker", "Redis", "CI/CD", "AWS"],
        "keywords": ["database", "orm", "authentication", "scalability", "microservices", "api", "security", "testing"],
        "education_requirements": ["B.Tech", "B.E", "MCA", "Bachelor", "Computer Science"],
        "min_experience_years": 0.0,
    },
    {
        "slug": "data-analyst",
        "title": "Data Analyst",
        "category": "Data & Analytics",
        "description": "Transforms raw datasets into actionable business insights using SQL, Python, statistics, and BI dashboards.",
        "required_skills": ["SQL", "Python", "Excel", "Data Analysis", "Data Visualization", "Statistics"],
        "preferred_skills": ["Pandas", "NumPy", "Power BI", "Tableau", "MySQL"],
        "keywords": ["analytics", "dashboard", "kpi", "reporting", "etl", "cleaning", "insights", "metrics"],
        "education_requirements": ["B.Tech", "B.Sc", "BCA", "Bachelor", "Statistics", "Mathematics"],
        "min_experience_years": 0.0,
    },
    {
        "slug": "software-engineer",
        "title": "Software Engineer",
        "category": "Software Engineering",
        "description": "Applies strong computer science fundamentals, algorithms, and full lifecycle engineering to build reliable software.",
        "required_skills": ["Python", "Java", "Data Structures", "Algorithms", "OOP", "SQL", "Git"],
        "preferred_skills": ["System Design", "REST APIs", "Docker", "Unit Testing", "Agile", "Linux"],
        "keywords": ["software engineering", "algorithms", "complexity", "testing", "debugging", "design patterns", "scalable"],
        "education_requirements": ["B.Tech", "B.E", "M.Tech", "Bachelor", "Computer Science"],
        "min_experience_years": 0.0,
    },
    {
        "slug": "machine-learning-engineer",
        "title": "Machine Learning Engineer",
        "category": "AI & Machine Learning",
        "description": "Builds, evaluates, and deploys predictive models and NLP pipelines using Python and ML frameworks.",
        "required_skills": ["Python", "Machine Learning", "Scikit-learn", "Pandas", "NumPy", "NLP", "Git"],
        "preferred_skills": ["PyTorch", "TensorFlow", "Deep Learning", "FastAPI", "Docker", "SQL"],
        "keywords": ["model", "training", "feature engineering", "tfidf", "evaluation", "precision", "recall", "pipeline"],
        "education_requirements": ["B.Tech", "M.Tech", "B.Sc", "Computer Science", "Data Science"],
        "min_experience_years": 0.0,
    },
]


class JobMatchingService:
    def __init__(self, db: Session):
        self.job_repo = JobRepository(db)

    def ensure_default_roles(self) -> None:
        for role_data in DEFAULT_JOB_ROLES:
            if not self.job_repo.get_role_by_slug(role_data["slug"]):
                self.job_repo.create_role(**role_data)

    def list_roles(self) -> List[JobRole]:
        self.ensure_default_roles()
        return self.job_repo.list_active_roles()

    def get_role(self, role_id: int) -> Optional[JobRole]:
        return self.job_repo.get_role_by_id(role_id)

    def create_job_description(self, user_id: int, payload: JobDescriptionCreate) -> JobDescription:
        keywords = extract_keywords_from_job_description(payload.raw_text, limit=25)
        return self.job_repo.create_description(
            user_id=user_id,
            job_role_id=payload.job_role_id,
            custom_role_title=payload.custom_role_title,
            raw_text=payload.raw_text,
            extracted_keywords=keywords,
        )

    def match(
        self,
        resume_text: str,
        target_role_title: str,
        required_skills: List[str],
        preferred_skills: List[str],
        role_keywords: List[str],
        job_description_text: Optional[str] = None,
    ) -> Dict[str, Any]:
        return match_resume_to_job(
            resume_text=resume_text,
            target_role_title=target_role_title,
            required_skills=required_skills,
            preferred_skills=preferred_skills,
            role_keywords=role_keywords,
            job_description_text=job_description_text,
        )
