from fastapi import APIRouter, Depends, File, Response, UploadFile, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.core.database import get_db
from app.models.user import User
from app.schemas.resume import ResumeDetailResponse, ResumeListResponse, ResumeResponse
from app.services.resume_service import ResumeService


router = APIRouter(prefix="/resumes", tags=["Resumes"])


def _to_resume_response(resume) -> ResumeResponse:
    preview = (resume.extracted_text or "")[:320]
    return ResumeResponse(
        id=resume.id,
        user_id=resume.user_id,
        original_filename=resume.original_filename,
        file_type=resume.file_type,
        file_size_bytes=resume.file_size_bytes,
        word_count=resume.word_count,
        extraction_method=resume.extraction_method,
        parse_status=resume.parse_status,
        extracted_text_preview=preview,
        created_at=resume.created_at,
    )


@router.post("/upload", response_model=ResumeResponse, status_code=status.HTTP_201_CREATED)
async def upload_resume(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    resume = await ResumeService(db).upload_and_parse(current_user.id, file)
    return _to_resume_response(resume)


@router.get("", response_model=ResumeListResponse)
def list_resumes(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    resumes = ResumeService(db).list_user_resumes(current_user.id)
    items = [_to_resume_response(r) for r in resumes]
    return ResumeListResponse(items=items, total=len(items))


@router.get("/{resume_id}", response_model=ResumeDetailResponse)
def get_resume(
    resume_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    resume = ResumeService(db).get_user_resume(resume_id, current_user.id)
    return ResumeDetailResponse(
        id=resume.id,
        user_id=resume.user_id,
        original_filename=resume.original_filename,
        file_type=resume.file_type,
        file_size_bytes=resume.file_size_bytes,
        word_count=resume.word_count,
        extraction_method=resume.extraction_method,
        parse_status=resume.parse_status,
        extracted_text_preview=(resume.extracted_text or "")[:320],
        extracted_text=resume.extracted_text,
        created_at=resume.created_at,
    )


@router.delete("/{resume_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_resume(
    resume_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    ResumeService(db).delete_user_resume(resume_id, current_user.id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
