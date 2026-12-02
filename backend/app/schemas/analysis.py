from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, ConfigDict, Field


class AnalyzeResumeRequest(BaseModel):
    resume_id: int
    job_role_id: Optional[int] = None
    custom_role_title: Optional[str] = Field(None, max_length=150)
    job_description_id: Optional[int] = None
    job_description_text: Optional[str] = Field(None, max_length=20000)


class SectionResultSchema(BaseModel):
    section_key: str
    section_name: str
    status: str  # Present, Partial, Missing
    score: float
    detected_content: List[str]
    missing_information: List[str]
    job_role_relevance: str
    improvement_suggestions: List[str]


class ATSScoreDetailSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    keyword_match_score: float
    technical_skills_score: float
    project_relevance_score: float
    education_match_score: float
    experience_relevance_score: float
    resume_structure_score: float
    readability_formatting_score: float
    matched_keywords: List[str]
    missing_keywords: List[str]
    explanation: str


class SkillItemSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    name: str
    category: str
    status: str  # matched, missing, recommended
    priority: str  # high, medium, low


class RecommendationSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    section_name: str
    priority: str
    title: str
    description: str
    action_item: str


class ResumeAnalysisResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    resume_id: int
    resume_filename: str = ""
    job_role_id: Optional[int] = None
    job_description_id: Optional[int] = None
    target_role_title: str
    ats_score: float
    score_label: str
    readiness_score: float
    readiness_category: str
    readiness_explanation: str
    section_analysis: List[SectionResultSchema]
    scoring_methodology: Dict[str, Any]
    ats_detail: ATSScoreDetailSchema
    skills: List[SkillItemSchema]
    recommendations: List[RecommendationSchema]
    created_at: datetime


class AnalysisHistoryItemSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    analysis_id: int
    resume_filename: str
    target_role_title: str
    ats_score: float
    readiness_category: str
    created_at: datetime


class DashboardStatsResponse(BaseModel):
    total_resumes_analyzed: int
    total_resumes_uploaded: int
    latest_ats_score: Optional[float] = None
    average_ats_score: Optional[float] = None
    latest_readiness_category: Optional[str] = None
    latest_target_role: Optional[str] = None
    latest_analysis_id: Optional[int] = None
    recent_analyses: List[AnalysisHistoryItemSchema]
    score_trend: List[Dict[str, Any]]
