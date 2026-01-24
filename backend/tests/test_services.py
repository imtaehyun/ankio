"""
Service layer tests
"""

import pytest
from datetime import datetime, timedelta
from unittest.mock import Mock, patch, AsyncMock
from sqlalchemy.orm import Session

from app.services.user_service import UserService
from app.services.email_service import EmailService
from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate
from app.core.security import get_password_hash, verify_password


class TestUserService:
    """Test UserService class"""

    @pytest.fixture
    def user_service(self, test_db_session):
        """Create UserService instance"""
        return UserService(test_db_session)

    @pytest.mark.unit
    def test_create_user(self, user_service, test_db_session):
        """Test user creation"""
        user_data = UserCreate(
            email="newuser@example.com",
            username="newuser",
            password="password123",
            full_name="New User"
        )

        user = user_service.create_user(user_data)

        assert user.email == user_data.email
        assert user.username == user_data.username
        assert user.full_name == user_data.full_name
        assert verify_password(user_data.password, user.hashed_password)
        assert user.is_active is True
        assert user.is_superuser is False

        # 데이터베이스에 저장되었는지 확인
        db_user = test_db_session.query(User).filter(
            User.email == user_data.email
        ).first()
        assert db_user is not None
        assert db_user.id == user.id

    @pytest.mark.unit
    def test_create_duplicate_user(self, user_service, test_user):
        """Test creating user with duplicate email"""
        user_data = UserCreate(
            email=test_user.email,  # 중복 이메일
            username="another",
            password="password123",
            full_name="Another User"
        )

        with pytest.raises(ValueError, match="이미 등록된 이메일입니다"):
            user_service.create_user(user_data)

    @pytest.mark.unit
    def test_get_user_by_email(self, user_service, test_user):
        """Test getting user by email"""
        user = user_service.get_user_by_email(test_user.email)

        assert user is not None
        assert user.id == test_user.id
        assert user.email == test_user.email

    @pytest.mark.unit
    def test_get_user_by_email_not_found(self, user_service):
        """Test getting non-existent user by email"""
        user = user_service.get_user_by_email("nonexistent@example.com")
        assert user is None

    @pytest.mark.unit
    def test_get_user_by_id(self, user_service, test_user):
        """Test getting user by ID"""
        user = user_service.get_user_by_id(test_user.id)

        assert user is not None
        assert user.id == test_user.id
        assert user.email == test_user.email

    @pytest.mark.unit
    def test_get_user_by_id_not_found(self, user_service):
        """Test getting non-existent user by ID"""
        user = user_service.get_user_by_id(999999)
        assert user is None

    @pytest.mark.unit
    def test_update_user(self, user_service, test_user):
        """Test updating user"""
        update_data = UserUpdate(
            full_name="Updated Name",
            username="updatedusername"
        )

        updated_user = user_service.update_user(test_user.id, update_data)

        assert updated_user.full_name == update_data.full_name
        assert updated_user.username == update_data.username
        assert updated_user.email == test_user.email  # 이메일은 변경되지 않음

    @pytest.mark.unit
    def test_update_user_password(self, user_service, test_user):
        """Test updating user password"""
        new_password = "newpassword123"

        success = user_service.update_password(
            test_user.id,
            "testpassword",  # 현재 비밀번호
            new_password
        )

        assert success is True

        # 새 비밀번호로 검증
        user = user_service.get_user_by_id(test_user.id)
        assert verify_password(new_password, user.hashed_password)

    @pytest.mark.unit
    def test_update_password_wrong_current(self, user_service, test_user):
        """Test updating password with wrong current password"""
        success = user_service.update_password(
            test_user.id,
            "wrongpassword",
            "newpassword123"
        )

        assert success is False

    @pytest.mark.unit
    def test_delete_user(self, user_service, test_user):
        """Test deleting user (soft delete)"""
        success = user_service.delete_user(test_user.id)

        assert success is True

        # 사용자가 비활성화되었는지 확인
        user = user_service.get_user_by_id(test_user.id)
        assert user.is_active is False

    @pytest.mark.unit
    def test_delete_nonexistent_user(self, user_service):
        """Test deleting non-existent user"""
        success = user_service.delete_user(999999)
        assert success is False

    @pytest.mark.unit
    def test_authenticate_user(self, user_service, test_user):
        """Test user authentication"""
        user = user_service.authenticate_user(
            test_user.email,
            "testpassword"
        )

        assert user is not None
        assert user.id == test_user.id

    @pytest.mark.unit
    def test_authenticate_user_wrong_password(self, user_service, test_user):
        """Test authentication with wrong password"""
        user = user_service.authenticate_user(
            test_user.email,
            "wrongpassword"
        )

        assert user is None

    @pytest.mark.unit
    def test_authenticate_inactive_user(self, user_service, test_user):
        """Test authentication of inactive user"""
        # 사용자 비활성화
        test_user.is_active = False
        user_service.db.commit()

        user = user_service.authenticate_user(
            test_user.email,
            "testpassword"
        )

        assert user is None

    @pytest.mark.unit
    def test_list_users(self, user_service, test_user, admin_user):
        """Test listing users"""
        users = user_service.list_users(skip=0, limit=10)

        assert len(users) == 2
        user_ids = [u.id for u in users]
        assert test_user.id in user_ids
        assert admin_user.id in user_ids

    @pytest.mark.unit
    def test_list_users_pagination(self, user_service, user_factory, test_db_session):
        """Test user listing with pagination"""
        # 여러 사용자 생성
        for i in range(5):
            user_factory.create_user(
                test_db_session,
                email=f"user{i}@example.com",
                username=f"user{i}"
            )

        # 첫 페이지
        page1 = user_service.list_users(skip=0, limit=3)
        assert len(page1) == 3

        # 두 번째 페이지
        page2 = user_service.list_users(skip=3, limit=3)
        assert len(page2) == 2

        # 페이지 간 중복 없음
        page1_ids = [u.id for u in page1]
        page2_ids = [u.id for u in page2]
        assert len(set(page1_ids) & set(page2_ids)) == 0


class TestEmailService:
    """Test EmailService class"""

    @pytest.fixture
    def email_service(self):
        """Create EmailService instance"""
        return EmailService()

    @pytest.mark.unit
    @patch('app.services.email_service.smtplib.SMTP')
    def test_send_email(self, mock_smtp_class, email_service):
        """Test sending email"""
        mock_smtp = Mock()
        mock_smtp_class.return_value.__enter__.return_value = mock_smtp

        success = email_service.send_email(
            to_email="user@example.com",
            subject="Test Subject",
            body="Test Body"
        )

        assert success is True
        mock_smtp.send_message.assert_called_once()

    @pytest.mark.unit
    @patch('app.services.email_service.smtplib.SMTP')
    def test_send_email_failure(self, mock_smtp_class, email_service):
        """Test email sending failure"""
        mock_smtp = Mock()
        mock_smtp.send_message.side_effect = Exception("SMTP Error")
        mock_smtp_class.return_value.__enter__.return_value = mock_smtp

        success = email_service.send_email(
            to_email="user@example.com",
            subject="Test Subject",
            body="Test Body"
        )

        assert success is False

    @pytest.mark.unit
    @patch.object(EmailService, 'send_email')
    def test_send_verification_email(self, mock_send_email, email_service):
        """Test sending verification email"""
        mock_send_email.return_value = True

        success = email_service.send_verification_email(
            to_email="user@example.com",
            verification_token="token123"
        )

        assert success is True
        mock_send_email.assert_called_once()

        # 이메일 내용 확인
        call_args = mock_send_email.call_args
        assert call_args[1]["to_email"] == "user@example.com"
        assert "이메일 인증" in call_args[1]["subject"]
        assert "token123" in call_args[1]["body"]

    @pytest.mark.unit
    @patch.object(EmailService, 'send_email')
    def test_send_password_reset_email(self, mock_send_email, email_service):
        """Test sending password reset email"""
        mock_send_email.return_value = True

        success = email_service.send_password_reset_email(
            to_email="user@example.com",
            reset_token="reset123"
        )

        assert success is True
        mock_send_email.assert_called_once()

        # 이메일 내용 확인
        call_args = mock_send_email.call_args
        assert call_args[1]["to_email"] == "user@example.com"
        assert "비밀번호 재설정" in call_args[1]["subject"]
        assert "reset123" in call_args[1]["body"]

    @pytest.mark.unit
    @patch.object(EmailService, 'send_email')
    def test_send_welcome_email(self, mock_send_email, email_service):
        """Test sending welcome email"""
        mock_send_email.return_value = True

        success = email_service.send_welcome_email(
            to_email="user@example.com",
            username="testuser"
        )

        assert success is True
        mock_send_email.assert_called_once()

        # 이메일 내용 확인
        call_args = mock_send_email.call_args
        assert call_args[1]["to_email"] == "user@example.com"
        assert "환영합니다" in call_args[1]["subject"]
        assert "testuser" in call_args[1]["body"]