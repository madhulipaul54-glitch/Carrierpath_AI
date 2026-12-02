from typing import List
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.core.database import get_db
from app.models.user import User
from app.schemas.analysis import (
    AnalysisHistoryItemSchema,
    AnalyzeResumeRequest,
    DashboardStatsResponse,
    ResumeAnalysisResponse,
)
from app.services.analysis_service import AnalysisService


router = APIRouter(prefix="/analysis", tags=["Resume Analysis"])


@router.post("/analyze", response_model=ResumeAnalysisResponse, status_code=status.HTTP_201_CREATED)
def analyze_resume(
    payload: AnalyzeResumeRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    service = AnalysisService(db)
    analysis = service.run_analysis(current_user.id, payload)
    return service.to_response(analysis)


@router.get("/history", response_model=List[AnalysisHistoryItemSchema])
def get_analysis_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return AnalysisService(db).get_history(current_user.id)


@router.get("/dashboard", response_model=DashboardStatsResponse)
def get_dashboard_stats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return AnalysisService(db).get_dashboard_stats(current_user.id)


@router.get("/{analysis_id}", response_model=ResumeAnalysisResponse)
def get_analysis_detail(
    analysis_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    service = AnalysisService(db)
    analysis = service.get_analysis(analysis_id, current_user.id)
    return service.to_response(analysis)
