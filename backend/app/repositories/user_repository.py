from typing import Optional
from sqlalchemy.orm import Session, joinedload

from app.models.user import User, UserProfile


class UserRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, user_id: int) -> Optional[User]:
        return (
            self.db.query(User)
            .options(joinedload(User.profile))
            .filter(User.id == user_id)
            .first()
        )

    def get_by_email(self, email: str) -> Optional[User]:
        return (
            self.db.query(User)
            .options(joinedload(User.profile))
            .filter(User.email == email.lower())
            .first()
        )

    def create(self, email: str, full_name: str, hashed_password: str) -> User:
        user = User(
            email=email.lower(),
            full_name=full_name.strip(),
            hashed_password=hashed_password,
        )
        self.db.add(user)
        self.db.flush()

        profile = UserProfile(user_id=user.id)
        self.db.add(profile)
        self.db.commit()
        self.db.refresh(user)
        return self.get_by_id(user.id)

    def update_profile(self, user: User, **fields) -> User:
        if "full_name" in fields and fields["full_name"] is not None:
            user.full_name = fields.pop("full_name").strip()
        else:
            fields.pop("full_name", None)

        profile = user.profile
        if profile is None:
            profile = UserProfile(user_id=user.id)
            self.db.add(profile)

        for key, value in fields.items():
            if value is not None and hasattr(profile, key):
                setattr(profile, key, value)

        self.db.commit()
        self.db.refresh(user)
        return self.get_by_id(user.id)
