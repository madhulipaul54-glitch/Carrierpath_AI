from typing import List, Optional
from sqlalchemy.orm import Session

from app.models.resume import Resume


class ResumeRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, **kwargs) -> Resume:
        resume = Resume(**kwargs)
        self.db.add(resume)
        self.db.commit()
        self.db.refresh(resume)
        return resume

    def list_by_user(self, user_id: int) -> List[Resume]:
        return (
            self.db.query(Resume)
            .filter(Resume.user_id == user_id)
            .order_by(Resume.created_at.desc())
            .all()
        )

    def get_by_id_and_user(self, resume_id: int, user_id: int) -> Optional[Resume]:
        return (
            self.db.query(Resume)
            .filter(Resume.id == resume_id, Resume.user_id == user_id)
            .first()
        )

    def count_by_user(self, user_id: int) -> int:
        return self.db.query(Resume).filter(Resume.user_id == user_id).count()

    def delete(self, resume: Resume) -> None:
        self.db.delete(resume)
        self.db.commit()
