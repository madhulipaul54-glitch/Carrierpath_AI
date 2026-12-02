from datetime import datetime, timezone
from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import relationship

from app.core.database import Base


def utc_now():
    return datetime.now(timezone.utc)


class ResumeAnalysis(Base):
    __tablename__ = "resume_analyses"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    resume_id = Column(Integer, ForeignKey("resumes.id", ondelete="CASCADE"), index=True, nullable=False)
    job_role_id = Column(Integer, ForeignKey("job_roles.id", ondelete="SET NULL"), nullable=True)
    job_description_id = Column(
        Integer, ForeignKey("job_descriptions.id", ondelete="SET NULL"), nullable=True
    )
    target_role_title = Column(String(150), nullable=False)
    ats_score = Column(Float, nullable=False)
    score_label = Column(String(50), nullable=False)
    readiness_score = Column(Float, nullable=False)
    readiness_category = Column(String(50), nullable=False)
    readiness_explanation = Column(Text, nullable=False)
    section_analysis = Column(JSON, default=list, nullable=False)
    scoring_methodology = Column(JSON, default=dict, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)

    user = relationship("User", back_populates="analyses")
    resume = relationship("Resume", back_populates="analyses")
    job_role = relationship("JobRole", back_populates="analyses")
    job_description = relationship("JobDescription", back_populates="analyses")
    ats_detail = relationship(
        "ATSScoreDetail",
        back_populates="analysis",
        uselist=False,
        cascade="all, delete-orphan",
    )
    skills = relationship("Skill", back_populates="analysis", cascade="all, delete-orphan")
    recommendations = relationship(
        "Recommendation", back_populates="analysis", cascade="all, delete-orphan"
    )
    history_entry = relationship(
        "AnalysisHistory",
        back_populates="analysis",
        uselist=False,
        cascade="all, delete-orphan",
    )


class ATSScoreDetail(Base):
    __tablename__ = "ats_score_details"

    id = Column(Integer, primary_key=True, index=True)
    analysis_id = Column(
        Integer, ForeignKey("resume_analyses.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    keyword_match_score = Column(Float, nullable=False)
    technical_skills_score = Column(Float, nullable=False)
    project_relevance_score = Column(Float, nullable=False)
    education_match_score = Column(Float, nullable=False)
    experience_relevance_score = Column(Float, nullable=False)
    resume_structure_score = Column(Float, nullable=False)
    readability_formatting_score = Column(Float, nullable=False)
    matched_keywords = Column(JSON, default=list, nullable=False)
    missing_keywords = Column(JSON, default=list, nullable=False)
    explanation = Column(Text, nullable=False)

    analysis = relationship("ResumeAnalysis", back_populates="ats_detail")


class Skill(Base):
    __tablename__ = "skills"

    id = Column(Integer, primary_key=True, index=True)
    analysis_id = Column(
        Integer, ForeignKey("resume_analyses.id", ondelete="CASCADE"), index=True, nullable=False
    )
    name = Column(String(100), nullable=False)
    category = Column(String(50), default="technical", nullable=False)
    status = Column(String(30), nullable=False)  # matched, missing, recommended
    priority = Column(String(20), default="medium", nullable=False)  # high, medium, low

    analysis = relationship("ResumeAnalysis", back_populates="skills")


class Recommendation(Base):
    __tablename__ = "recommendations"

    id = Column(Integer, primary_key=True, index=True)
    analysis_id = Column(
        Integer, ForeignKey("resume_analyses.id", ondelete="CASCADE"), index=True, nullable=False
    )
    section_name = Column(String(100), nullable=False)
    priority = Column(String(20), default="medium", nullable=False)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    action_item = Column(Text, nullable=False)

    analysis = relationship("ResumeAnalysis", back_populates="recommendations")


class AnalysisHistory(Base):
    __tablename__ = "analysis_history"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    analysis_id = Column(
        Integer, ForeignKey("resume_analyses.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    resume_filename = Column(String(255), nullable=False)
    target_role_title = Column(String(150), nullable=False)
    ats_score = Column(Float, nullable=False)
    readiness_category = Column(String(50), nullable=False)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)

    user = relationship("User", back_populates="history_entries")
    analysis = relationship("ResumeAnalysis", back_populates="history_entry")
