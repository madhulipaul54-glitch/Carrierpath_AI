from typing import List, Optional
from sqlalchemy.orm import Session

from app.models.job import JobDescription, JobRole


class JobRepository:
    def __init__(self, db: Session):
        self.db = db

    def list_active_roles(self) -> List[JobRole]:
        return (
            self.db.query(JobRole)
            .filter(JobRole.is_active.is_(True))
            .order_by(JobRole.title.asc())
            .all()
        )

    def get_role_by_id(self, role_id: int) -> Optional[JobRole]:
        return self.db.query(JobRole).filter(JobRole.id == role_id).first()

    def get_role_by_slug(self, slug: str) -> Optional[JobRole]:
        return self.db.query(JobRole).filter(JobRole.slug == slug).first()

    def create_role(self, **kwargs) -> JobRole:
        role = JobRole(**kwargs)
        self.db.add(role)
        self.db.commit()
        self.db.refresh(role)
        return role

    def create_description(self, **kwargs) -> JobDescription:
        jd = JobDescription(**kwargs)
        self.db.add(jd)
        self.db.commit()
        self.db.refresh(jd)
        return jd

    def get_description_by_id_and_user(
        self, jd_id: int, user_id: int
    ) -> Optional[JobDescription]:
        return (
            self.db.query(JobDescription)
            .filter(JobDescription.id == jd_id, JobDescription.user_id == user_id)
            .first()
        )
