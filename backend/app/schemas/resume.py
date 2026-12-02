from datetime import datetime
from typing import List
from pydantic import BaseModel, ConfigDict


class ResumeResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    original_filename: str
    file_type: str
    file_size_bytes: int
    word_count: int
    extraction_method: str
    parse_status: str
    extracted_text_preview: str = ""
    created_at: datetime


class ResumeDetailResponse(ResumeResponse):
    extracted_text: str


class ResumeListResponse(BaseModel):
    items: List[ResumeResponse]
    total: int
