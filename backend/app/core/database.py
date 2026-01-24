"""
Database configuration and session management
"""

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from typing import Generator
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Database URL from environment variable or use SQLite for development
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./ankio.db")

# Create engine
if DATABASE_URL.startswith("sqlite"):
    # SQLite 연결 옵션
    engine = create_engine(
        DATABASE_URL,
        connect_args={"check_same_thread": False},
        echo=True  # 개발 환경에서 SQL 쿼리 로그 출력
    )
else:
    # PostgreSQL 등 다른 데이터베이스 연결
    engine = create_engine(DATABASE_URL, echo=True)

# Create session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for models
Base = declarative_base()


def get_db() -> Generator[Session, None, None]:
    """
    Database session dependency for FastAPI

    Yields:
        Database session
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """
    Initialize database tables

    Creates all tables defined in models
    """
    from app.models import user  # Import models to register them
    Base.metadata.create_all(bind=engine)


def close_db():
    """
    Close database connection
    """
    engine.dispose()