from pathlib import Path
from typing import Dict, List, Optional
from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parent.parent.parent


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    APP_NAME: str = "CareerPath AI"
    APP_VERSION: str = "1.0.0"
    API_V1_PREFIX: str = "/api/v1"
    ENVIRONMENT: str = "development"
    DEBUG: bool = True

    SECRET_KEY: str = "careerpath-ai-dev-secret-key-change-in-production-32bytes"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440

    DATABASE_URL: str = f"sqlite:///{(BASE_DIR / 'careerpath.db').as_posix()}"

    MAX_FILE_SIZE_MB: int = 10
    UPLOAD_DIR: str = "app/storage/resumes"
    ALLOWED_EXTENSIONS: List[str] = [".pdf", ".docx", ".txt", ".jpg", ".jpeg"]

    CORS_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000"
    CORS_ORIGIN_REGEX: Optional[str] = (
        r"^https?://(localhost|127\.0\.0\.1|10\.\d+\.\d+\.\d+|192\.168\.\d+\.\d+|"
        r"172\.(1[6-9]|2\d|3[01])\.\d+\.\d+)(:\d+)?$"
    )
    TESSERACT_CMD: Optional[str] = None

    @field_validator("DATABASE_URL", mode="before")
    @classmethod
    def _normalize_database_url(cls, value: str) -> str:
        """Resolve relative SQLite URLs against BASE_DIR and normalize Postgres URLs to use psycopg."""
        if not isinstance(value, str):
            return value
        if value.startswith("sqlite:///./"):
            rel_path = value[len("sqlite:///./"):]
            return f"sqlite:///{(BASE_DIR / rel_path).as_posix()}"
        if value.startswith("postgres://"):
            return "postgresql+psycopg://" + value[len("postgres://"):]
        if value.startswith("postgresql://"):
            return "postgresql+psycopg://" + value[len("postgresql://"):]
        return value

    # Transparent, configurable ATS scoring weights (sum = 1.0)
    ATS_WEIGHTS: Dict[str, float] = {
        "keyword_match": 0.25,
        "technical_skills": 0.25,
        "project_relevance": 0.15,
        "education_match": 0.10,
        "experience_relevance": 0.10,
        "resume_structure": 0.10,
        "readability_formatting": 0.05,
    }

    model_config = SettingsConfigDict(
        env_file=str(BASE_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def cors_origins_list(self) -> List[str]:
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]

    @property
    def upload_path(self) -> Path:
        path = Path(self.UPLOAD_DIR)
        if not path.is_absolute():
            path = BASE_DIR / path
        path.mkdir(parents=True, exist_ok=True)
        return path

    @property
    def max_file_size_bytes(self) -> int:
        return self.MAX_FILE_SIZE_MB * 1024 * 1024


settings = Settings()
