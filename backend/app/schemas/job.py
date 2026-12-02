from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, ConfigDict, Field


class JobRoleResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    slug: str
    title: str
    category: str
    description: str
    required_skills: List[str]
    preferred_skills: List[str]
    keywords: List[str]
    education_requirements: List[str]
    min_experience_years: float


class JobDescriptionCreate(BaseModel):
    job_role_id: Optional[int] = None
    custom_role_title: Optional[str] = Field(None, max_length=150)
    raw_text: str = Field(..., min_length=20, max_length=20000)


class JobDescriptionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    job_role_id: Optional[int] = None
    custom_role_title: Optional[str] = None
    raw_text: str
    extracted_keywords: List[str]
    created_at: datetime
