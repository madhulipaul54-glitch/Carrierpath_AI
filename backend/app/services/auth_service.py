from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.security import create_access_token, hash_password, verify_password
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.user import (
    TokenResponse,
    UserLoginRequest,
    UserProfileUpdate,
    UserRegisterRequest,
    UserResponse,
)


class AuthService:
    def __init__(self, db: Session):
        self.user_repo = UserRepository(db)

    def register(self, payload: UserRegisterRequest) -> TokenResponse:
        existing = self.user_repo.get_by_email(payload.email)
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="An account with this email already exists.",
            )

        hashed = hash_password(payload.password)
        user = self.user_repo.create(
            email=payload.email,
            full_name=payload.full_name,
            hashed_password=hashed,
        )
        token = create_access_token(subject=str(user.id))
        return TokenResponse(access_token=token, user=UserResponse.model_validate(user))

    def login(self, payload: UserLoginRequest) -> TokenResponse:
        user = self.user_repo.get_by_email(payload.email)
        if not user or not verify_password(payload.password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password.",
            )
        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="This account is inactive.",
            )

        token = create_access_token(subject=str(user.id))
        return TokenResponse(access_token=token, user=UserResponse.model_validate(user))

    def update_profile(self, user: User, payload: UserProfileUpdate) -> UserResponse:
        update_data = payload.model_dump(exclude_unset=True)
        updated_user = self.user_repo.update_profile(user, **update_data)
        return UserResponse.model_validate(updated_user)
