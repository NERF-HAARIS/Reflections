from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from backend/.env and environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    APP_NAME: str = "Reflections API"
    ENVIRONMENT: str = "development"

    # Database (Neon PostgreSQL + pgvector)
    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/reflections"
    DIRECT_DATABASE_URL: str = "postgresql://postgres:postgres@localhost:5432/reflections"

    # Security / JWT
    JWT_SECRET: str = "dev-only-change-in-production-secret-key"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 10080  # 7 days

    # LLM Providers (Groq + Google Gemini only)
    GROQ_API_KEY: str = ""
    GEMINI_API_KEY: str = ""

    # CORS
    CORS_ORIGINS: str = "http://localhost:3000"

    @property
    def cors_origins_list(self) -> list[str]:
        return [
            origin.strip()
            for origin in self.CORS_ORIGINS.split(",")
            if origin.strip() and "*" not in origin
        ]


@lru_cache
def get_settings() -> Settings:
    return Settings()
