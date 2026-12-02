from pathlib import Path
from typing import List
import uuid

from fastapi import HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.ai_engine.ocr_engine import ResumeExtractionError
from app.ai_engine.text_extractor import extract_resume_text
from app.core.config import settings
from app.models.resume import Resume
from app.repositories.resume_repository import ResumeRepository
from app.utils.file_validator import validate_upload_file


class ResumeService:
    def __init__(self, db: Session):
        self.resume_repo = ResumeRepository(db)

    @staticmethod
    def _to_portable_storage_path(file_path: Path) -> str:
        """Store resume paths relative to settings.upload_path so DB records stay portable across devices."""
        try:
            return file_path.resolve().relative_to(settings.upload_path.resolve()).as_posix()
        except ValueError:
            return file_path.as_posix()

    @staticmethod
    def _resolve_resume_file_path(resume: Resume) -> Path:
        """Resolve a stored resume path on any device, supporting both relative and legacy absolute paths."""
        stored = Path(resume.file_path)
        if stored.is_absolute():
            if stored.exists():
                return stored
            # Fallback if the DB was moved from another device that stored an absolute path
            return settings.upload_path / str(resume.user_id) / resume.stored_filename
        return settings.upload_path / stored

    async def upload_and_parse(self, user_id: int, file: UploadFile) -> Resume:
        content = await file.read()
        original_filename, file_type = validate_upload_file(file, content)

        user_dir = settings.upload_path / str(user_id)
        user_dir.mkdir(parents=True, exist_ok=True)

        stored_filename = f"{uuid.uuid4().hex}.{file_type}"
        file_path = user_dir / stored_filename
        file_path.write_bytes(content)

        try:
            extracted_text, extraction_method = extract_resume_text(file_path, file_type)
        except ResumeExtractionError as exc:
            try:
                file_path.unlink(missing_ok=True)
            except OSError:
                pass
            raise HTTPException(
                status_code=422,
                detail=str(exc),
            ) from exc
        except Exception as exc:
            try:
                file_path.unlink(missing_ok=True)
            except OSError:
                pass
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Unexpected error while processing resume: {exc}",
            ) from exc

        word_count = len(extracted_text.split())
        return self.resume_repo.create(
            user_id=user_id,
            original_filename=original_filename,
            stored_filename=stored_filename,
            file_path=self._to_portable_storage_path(file_path),
            file_type=file_type,
            file_size_bytes=len(content),
            extracted_text=extracted_text,
            word_count=word_count,
            extraction_method=extraction_method,
            parse_status="parsed",
        )

    def list_user_resumes(self, user_id: int) -> List[Resume]:
        return self.resume_repo.list_by_user(user_id)

    def get_user_resume(self, resume_id: int, user_id: int) -> Resume:
        resume = self.resume_repo.get_by_id_and_user(resume_id, user_id)
        if not resume:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Resume not found.",
            )
        return resume

    def delete_user_resume(self, resume_id: int, user_id: int) -> None:
        resume = self.get_user_resume(resume_id, user_id)
        file_path = self._resolve_resume_file_path(resume)
        if file_path.exists():
            file_path.unlink(missing_ok=True)
        self.resume_repo.delete(resume)
