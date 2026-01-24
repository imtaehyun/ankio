"""
Pytest fixtures and configuration for test suite
"""

import pytest
import asyncio
from typing import Generator, AsyncGenerator
from datetime import datetime
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from fastapi.testclient import TestClient
from httpx import AsyncClient, ASGITransport

from app.main import app
from app.core.database import Base, get_db
from app.core.config import settings
from app.models.user import User
from app.core.security import get_password_hash


# 테스트용 데이터베이스 URL
TEST_DATABASE_URL = "sqlite:///:memory:"
TEST_ASYNC_DATABASE_URL = "sqlite+aiosqlite:///:memory:"


@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="function")
def test_db_engine():
    """Create a test database engine"""
    engine = create_engine(
        TEST_DATABASE_URL,
        connect_args={"check_same_thread": False},
        poolclass=None,
    )
    Base.metadata.create_all(bind=engine)
    yield engine
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


@pytest.fixture(scope="function")
def test_db_session(test_db_engine) -> Generator[Session, None, None]:
    """Create a test database session"""
    TestingSessionLocal = sessionmaker(
        autocommit=False, autoflush=False, bind=test_db_engine
    )
    session = TestingSessionLocal()

    try:
        yield session
    finally:
        session.close()


@pytest.fixture(scope="function")
async def async_test_db_engine():
    """Create an async test database engine"""
    engine = create_async_engine(
        TEST_ASYNC_DATABASE_URL,
        connect_args={"check_same_thread": False},
        poolclass=None,
    )

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    yield engine

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

    await engine.dispose()


@pytest.fixture(scope="function")
async def async_test_db_session(
    async_test_db_engine
) -> AsyncGenerator[AsyncSession, None]:
    """Create an async test database session"""
    async_session_maker = async_sessionmaker(
        async_test_db_engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )

    async with async_session_maker() as session:
        yield session


@pytest.fixture(scope="function")
def test_client(test_db_session) -> TestClient:
    """Create a test client with test database"""

    def override_get_db():
        try:
            yield test_db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as client:
        yield client

    app.dependency_overrides.clear()


@pytest.fixture(scope="function")
async def async_client(async_test_db_session) -> AsyncGenerator[AsyncClient, None]:
    """Create an async test client"""

    async def override_get_db():
        yield async_test_db_session

    app.dependency_overrides[get_db] = override_get_db

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client

    app.dependency_overrides.clear()


@pytest.fixture
def test_user(test_db_session) -> User:
    """Create a test user"""
    user = User(
        email="test@example.com",
        username="testuser",
        full_name="Test User",
        hashed_password=get_password_hash("testpassword"),
        is_active=True,
        is_superuser=False,
        created_at=datetime.utcnow(),
    )
    test_db_session.add(user)
    test_db_session.commit()
    test_db_session.refresh(user)
    return user


@pytest.fixture
async def async_test_user(async_test_db_session) -> User:
    """Create an async test user"""
    user = User(
        email="test@example.com",
        username="testuser",
        full_name="Test User",
        hashed_password=get_password_hash("testpassword"),
        is_active=True,
        is_superuser=False,
        created_at=datetime.utcnow(),
    )
    async_test_db_session.add(user)
    await async_test_db_session.commit()
    await async_test_db_session.refresh(user)
    return user


@pytest.fixture
def admin_user(test_db_session) -> User:
    """Create an admin user"""
    user = User(
        email="admin@example.com",
        username="admin",
        full_name="Admin User",
        hashed_password=get_password_hash("adminpassword"),
        is_active=True,
        is_superuser=True,
        created_at=datetime.utcnow(),
    )
    test_db_session.add(user)
    test_db_session.commit()
    test_db_session.refresh(user)
    return user


@pytest.fixture
def auth_headers(test_client, test_user) -> dict:
    """Get authentication headers for test user"""
    response = test_client.post(
        "/api/v1/auth/login",
        json={
            "email": test_user.email,
            "password": "testpassword"
        }
    )
    assert response.status_code == 200
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
async def async_auth_headers(async_client, async_test_user) -> dict:
    """Get async authentication headers for test user"""
    response = await async_client.post(
        "/api/v1/auth/login",
        json={
            "email": async_test_user.email,
            "password": "testpassword"
        }
    )
    assert response.status_code == 200
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


# 테스트 데이터 팩토리
class UserFactory:
    """Factory for creating test users"""

    @staticmethod
    def create_user_data(
        email: str = "newuser@example.com",
        username: str = "newuser",
        password: str = "password123",
        full_name: str = "New User"
    ) -> dict:
        """Create user registration data"""
        return {
            "email": email,
            "username": username,
            "password": password,
            "full_name": full_name
        }

    @staticmethod
    def create_user(
        session: Session,
        email: str = "user@example.com",
        username: str = "user",
        password: str = "password123",
        full_name: str = "User",
        is_active: bool = True,
        is_superuser: bool = False
    ) -> User:
        """Create and persist a user"""
        user = User(
            email=email,
            username=username,
            full_name=full_name,
            hashed_password=get_password_hash(password),
            is_active=is_active,
            is_superuser=is_superuser,
            created_at=datetime.utcnow(),
        )
        session.add(user)
        session.commit()
        session.refresh(user)
        return user


@pytest.fixture
def user_factory():
    """User factory fixture"""
    return UserFactory()