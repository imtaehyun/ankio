"""
Tests for user management endpoints and services
"""

import pytest
from datetime import datetime, timedelta
from unittest.mock import Mock, patch, MagicMock
from sqlalchemy.orm import Session

from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate, UserProfileUpdate
from app.services.user_service import UserService
from app.services.email_service import EmailService
from app.core.security import get_password_hash, verify_password


class TestUserService:
    """Tests for UserService"""

    @pytest.fixture
    def db_session(self):
        """Mock database session"""
        session = Mock(spec=Session)
        return session

    @pytest.fixture
    def user_service(self, db_session):
        """UserService instance with mocked database"""
        return UserService(db_session)

    @pytest.fixture
    def sample_user(self):
        """Sample user object"""
        user = User()
        user.id = 1
        user.email = "test@example.com"
        user.username = "testuser"
        user.full_name = "Test User"
        user.hashed_password = get_password_hash("password123")
        user.is_active = True
        user.is_superuser = False
        user.email_verified = False
        user.created_at = datetime.utcnow()
        user.updated_at = datetime.utcnow()
        return user

    def test_get_user_by_id(self, user_service, db_session, sample_user):
        """Test getting user by ID"""
        # Mock the query chain
        query_mock = Mock()
        filter_mock = Mock()

        db_session.query.return_value = query_mock
        query_mock.filter.return_value = filter_mock
        filter_mock.first.return_value = sample_user

        # Test
        result = user_service.get_user_by_id(1)

        # Assertions
        assert result == sample_user
        db_session.query.assert_called_once_with(User)
        query_mock.filter.assert_called_once()

    def test_get_user_by_email(self, user_service, db_session, sample_user):
        """Test getting user by email"""
        # Mock the query chain
        query_mock = Mock()
        filter_mock = Mock()

        db_session.query.return_value = query_mock
        query_mock.filter.return_value = filter_mock
        filter_mock.first.return_value = sample_user

        # Test
        result = user_service.get_user_by_email("test@example.com")

        # Assertions
        assert result == sample_user
        db_session.query.assert_called_once_with(User)
        query_mock.filter.assert_called_once()

    def test_create_user(self, user_service, db_session):
        """Test creating a new user"""
        # Mock the query chain for checking existing user
        query_mock = Mock()
        filter_mock = Mock()

        db_session.query.return_value = query_mock
        query_mock.filter.return_value = filter_mock
        filter_mock.first.return_value = None  # No existing user

        # Create user data
        user_data = UserCreate(
            email="newuser@example.com",
            username="newuser",
            password="password123",
            full_name="New User"
        )

        # Test
        result = user_service.create_user(user_data)

        # Assertions
        db_session.add.assert_called_once()
        db_session.commit.assert_called_once()
        db_session.refresh.assert_called_once()

    def test_create_user_duplicate_email(self, user_service, db_session, sample_user):
        """Test creating user with duplicate email raises error"""
        # Mock the query chain to return existing user
        query_mock = Mock()
        filter_mock = Mock()

        db_session.query.return_value = query_mock
        query_mock.filter.return_value = filter_mock
        filter_mock.first.return_value = sample_user  # Existing user found

        # Create user data with duplicate email
        user_data = UserCreate(
            email="test@example.com",
            username="anotheruser",
            password="password123"
        )

        # Test and assert
        with pytest.raises(ValueError) as exc_info:
            user_service.create_user(user_data)

        assert "이미 등록된 이메일입니다" in str(exc_info.value)

    def test_update_user(self, user_service, db_session, sample_user):
        """Test updating user information"""
        # Mock get_user_by_id
        user_service.get_user_by_id = Mock(return_value=sample_user)

        # Mock query for checking conflicts
        query_mock = Mock()
        filter_mock = Mock()

        db_session.query.return_value = query_mock
        query_mock.filter.return_value = filter_mock
        filter_mock.first.return_value = None  # No conflicts

        # Update data
        update_data = UserUpdate(full_name="Updated Name")

        # Test
        result = user_service.update_user(1, update_data)

        # Assertions
        assert result == sample_user
        db_session.commit.assert_called_once()
        db_session.refresh.assert_called_once()

    def test_authenticate_user_success(self, user_service, sample_user):
        """Test successful user authentication"""
        # Mock get_user_by_email
        user_service.get_user_by_email = Mock(return_value=sample_user)

        # Test with correct password
        result = user_service.authenticate_user("test@example.com", "password123")

        # Assertions
        assert result == sample_user

    def test_authenticate_user_wrong_password(self, user_service, sample_user):
        """Test authentication with wrong password"""
        # Mock get_user_by_email
        user_service.get_user_by_email = Mock(return_value=sample_user)

        # Test with wrong password
        result = user_service.authenticate_user("test@example.com", "wrongpassword")

        # Assertions
        assert result is None

    def test_authenticate_user_not_found(self, user_service):
        """Test authentication with non-existent user"""
        # Mock get_user_by_email to return None
        user_service.get_user_by_email = Mock(return_value=None)

        # Test
        result = user_service.authenticate_user("nonexistent@example.com", "password")

        # Assertions
        assert result is None

    def test_request_password_reset(self, user_service, db_session, sample_user):
        """Test requesting password reset"""
        # Mock get_user_by_email
        user_service.get_user_by_email = Mock(return_value=sample_user)

        # Test
        token = user_service.request_password_reset("test@example.com")

        # Assertions
        assert token is not None
        assert len(token) == 32  # Token should be 32 characters (16 bytes hex)
        db_session.commit.assert_called_once()

    def test_reset_password(self, user_service, db_session, sample_user):
        """Test resetting password with valid token"""
        # Setup user with reset token
        sample_user.password_reset_token = "valid_token"
        sample_user.password_reset_token_expires_at = datetime.utcnow() + timedelta(hours=1)

        # Mock the query chain
        query_mock = Mock()
        filter_mock = Mock()

        db_session.query.return_value = query_mock
        query_mock.filter.return_value = filter_mock
        filter_mock.first.return_value = sample_user

        # Test
        result = user_service.reset_password("valid_token", "newpassword123")

        # Assertions
        assert result is True
        assert sample_user.password_reset_token is None
        assert sample_user.password_reset_token_expires_at is None
        db_session.commit.assert_called_once()

    def test_verify_email(self, user_service, db_session, sample_user):
        """Test email verification"""
        # Setup user with verification token
        sample_user.email_verification_token = "valid_token"
        sample_user.email_verification_token_expires_at = datetime.utcnow() + timedelta(hours=24)

        # Mock the query chain
        query_mock = Mock()
        filter_mock = Mock()

        db_session.query.return_value = query_mock
        query_mock.filter.return_value = filter_mock
        filter_mock.first.return_value = sample_user

        # Test
        result = user_service.verify_email("valid_token")

        # Assertions
        assert result is True
        assert sample_user.email_verified is True
        assert sample_user.email_verification_token is None
        db_session.commit.assert_called_once()


class TestEmailService:
    """Tests for EmailService"""

    @pytest.fixture
    def email_service(self):
        """EmailService instance"""
        return EmailService()

    @patch('app.services.email_service.logger')
    def test_send_verification_email(self, mock_logger, email_service):
        """Test sending verification email"""
        # Test
        result = email_service.send_verification_email(
            "test@example.com",
            "testuser",
            "verification_token_123"
        )

        # Assertions
        assert result is True
        mock_logger.info.assert_called()

    @patch('app.services.email_service.logger')
    def test_send_password_reset_email(self, mock_logger, email_service):
        """Test sending password reset email"""
        # Test
        result = email_service.send_password_reset_email(
            "test@example.com",
            "testuser",
            "reset_token_123"
        )

        # Assertions
        assert result is True
        mock_logger.info.assert_called()

    @patch('app.services.email_service.logger')
    def test_send_welcome_email(self, mock_logger, email_service):
        """Test sending welcome email"""
        # Test
        result = email_service.send_welcome_email(
            "test@example.com",
            "testuser"
        )

        # Assertions
        assert result is True
        mock_logger.info.assert_called()


class TestUserEndpoints:
    """Tests for user management API endpoints"""

    @pytest.fixture
    def client(self):
        """Test client fixture"""
        from fastapi.testclient import TestClient
        from app.main import app
        return TestClient(app)

    @pytest.fixture
    def auth_headers(self):
        """Authentication headers for testing"""
        # This would be replaced with actual token generation in integration tests
        return {"Authorization": "Bearer test_token"}

    @pytest.fixture
    def admin_headers(self):
        """Admin authentication headers for testing"""
        # This would be replaced with actual admin token in integration tests
        return {"Authorization": "Bearer admin_token"}

    @patch('app.api.v1.endpoints.users.UserService')
    @patch('app.api.v1.endpoints.users.get_current_active_user')
    def test_get_current_user_profile(self, mock_get_user, mock_service, client):
        """Test getting current user profile"""
        # Mock current user
        mock_user = Mock()
        mock_user.id = 1
        mock_user.email = "test@example.com"
        mock_user.username = "testuser"
        mock_user.full_name = "Test User"
        mock_user.email_verified = True
        mock_user.created_at = datetime.utcnow()
        mock_get_user.return_value = mock_user

        # This test would require proper FastAPI dependency injection setup
        # In a real test environment, you would use proper fixtures and mocking

    @patch('app.api.v1.endpoints.users.UserService')
    @patch('app.api.v1.endpoints.users.EmailService')
    def test_request_password_reset(self, mock_email_service, mock_user_service, client):
        """Test requesting password reset"""
        # Mock services
        mock_service_instance = Mock()
        mock_user_service.return_value = mock_service_instance

        mock_user = Mock()
        mock_user.email = "test@example.com"
        mock_user.username = "testuser"
        mock_service_instance.get_user_by_email.return_value = mock_user
        mock_service_instance.request_password_reset.return_value = "reset_token"

        # This test would require proper API testing setup
        # In a real test environment, you would make actual HTTP requests


def test_password_hashing():
    """Test password hashing and verification"""
    password = "testpassword123"

    # Hash password
    hashed = get_password_hash(password)

    # Verify correct password
    assert verify_password(password, hashed) is True

    # Verify wrong password
    assert verify_password("wrongpassword", hashed) is False

    # Ensure hash is different each time (due to salt)
    hashed2 = get_password_hash(password)
    assert hashed != hashed2