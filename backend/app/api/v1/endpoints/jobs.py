from typing import List
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.core.database import get_db
from app.models.user import User
from app.schemas.job import JobDescriptionCreate, JobDescriptionResponse, JobRoleResponse
from app.services.job_matching_service import JobMatchingService


router = APIRouter(prefix="/jobs", tags=["Job Roles & Descriptions"])


@router.get("/roles", response_model=List[JobRoleResponse])
def list_job_roles(db: Session = Depends(get_db)):
    return JobMatchingService(db).list_roles()


@router.post(
    "/description",
    response_model=JobDescriptionResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_job_description(
    payload: JobDescriptionCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return JobMatchingService(db).create_job_description(current_user.id, payload)
