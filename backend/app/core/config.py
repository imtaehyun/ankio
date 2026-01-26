"""
Application configuration settings
"""

from typing import Union
import os
from pydantic_settings import BaseSettings
from pydantic import field_validator


class Settings(BaseSettings):
    """Application settings"""

    # Project Info
    PROJECT_NAME: str = "Ankio Backend"
    VERSION: str = "0.1.0"
    API_V1_STR: str = "/api/v1"

    # Security - Load from environment variables
    SECRET_KEY: str = os.getenv("SECRET_KEY", "change-this-secret-key-in-production")
    ALGORITHM: str = os.getenv("ALGORITHM", "HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))
    REFRESH_TOKEN_EXPIRE_DAYS: int = int(os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", "7"))

    # JWT Secrets
    JWT_SECRET_KEY: str = os.getenv("JWT_SECRET_KEY", SECRET_KEY)
    JWT_REFRESH_SECRET_KEY: str = os.getenv("JWT_REFRESH_SECRET_KEY", SECRET_KEY + "-refresh")

    # CORS - Store as string, convert to list via validator
    BACKEND_CORS_ORIGINS: str = "http://localhost:3000,http://localhost:8000,https://localhost:3000,https://localhost:8000"

    @field_validator("BACKEND_CORS_ORIGINS", mode='after')
    @classmethod
    def parse_cors_origins(cls, v: str) -> list[str]:
        """Parse CORS origins from comma-separated string"""
        if isinstance(v, str):
            return [origin.strip() for origin in v.split(",") if origin.strip()]
        return v

    # Database
    DATABASE_URL: str = "sqlite:///./ankio.db"

    # Redis (optional)
    REDIS_URL: str = "redis://localhost:6379"

    # Email
    EMAIL_FROM: str = os.getenv("EMAIL_FROM", "noreply@ankio.com")
    EMAIL_FROM_NAME: str = os.getenv("EMAIL_FROM_NAME", "Ankio")
    ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development")

    # Frontend URL
    FRONTEND_URL: str = os.getenv("FRONTEND_URL", "http://localhost:3000")

    class Config:
        case_sensitive = True
        env_file = ".env"
        env_file_encoding = "utf-8"
        # Don't error if .env file is missing
        extra = "ignore"


settings = Settings()