"""
Model tests
"""

import pytest
from datetime import datetime, timedelta
from sqlalchemy.exc import IntegrityError

from app.models.user import User
from app.core.security import get_password_hash


class TestUserModel:
    """Test User model"""

    @pytest.mark.unit
    def test_create_user_model(self, test_db_session):
        """Test creating a user model"""
        user = User(
            email="model@example.com",
            username="modeluser",
            full_name="Model User",
            hashed_password=get_password_hash("password123"),
            is_active=True,
            is_superuser=False,
            created_at=datetime.utcnow(),
        )

        test_db_session.add(user)
        test_db_session.commit()
        test_db_session.refresh(user)

        assert user.id is not None
        assert user.email == "model@example.com"
        assert user.username == "modeluser"
        assert user.full_name == "Model User"
        assert user.is_active is True
        assert user.is_superuser is False
        assert user.created_at is not None
        assert user.updated_at is not None

    @pytest.mark.unit
    def test_user_repr(self, test_user):
        """Test User model __repr__ method"""
        repr_str = repr(test_user)
        assert f"User(id={test_user.id}" in repr_str
        assert test_user.email in repr_str

    @pytest.mark.unit
    def test_user_str(self, test_user):
        """Test User model __str__ method"""
        str_repr = str(test_user)
        assert test_user.email in str_repr or test_user.username in str_repr

    @pytest.mark.unit
    def test_unique_email_constraint(self, test_db_session, test_user):
        """Test unique email constraint"""
        duplicate_user = User(
            email=test_user.email,  # 중복 이메일
            username="different",
            full_name="Different User",
            hashed_password=get_password_hash("password123"),
        )

        test_db_session.add(duplicate_user)

        with pytest.raises(IntegrityError):
            test_db_session.commit()

    @pytest.mark.unit
    def test_unique_username_constraint(self, test_db_session, test_user):
        """Test unique username constraint"""
        duplicate_user = User(
            email="different@example.com",
            username=test_user.username,  # 중복 사용자명
            full_name="Different User",
            hashed_password=get_password_hash("password123"),
        )

        test_db_session.add(duplicate_user)

        with pytest.raises(IntegrityError):
            test_db_session.commit()

    @pytest.mark.unit
    def test_user_timestamps(self, test_db_session):
        """Test user timestamp fields"""
        user = User(
            email="timestamp@example.com",
            username="timestampuser",
            full_name="Timestamp User",
            hashed_password=get_password_hash("password123"),
        )

        test_db_session.add(user)
        test_db_session.commit()
        test_db_session.refresh(user)

        assert user.created_at is not None
        assert user.updated_at is not None
        assert user.created_at <= user.updated_at

        # 업데이트 시 updated_at 변경 확인
        original_updated_at = user.updated_at
        user.full_name = "Updated Name"
        test_db_session.commit()
        test_db_session.refresh(user)

        assert user.updated_at > original_updated_at

    @pytest.mark.unit
    def test_user_default_values(self, test_db_session):
        """Test user default field values"""
        user = User(
            email="defaults@example.com",
            username="defaultuser",
            hashed_password=get_password_hash("password123"),
            # full_name, is_active, is_superuser는 기본값 사용
        )

        test_db_session.add(user)
        test_db_session.commit()
        test_db_session.refresh(user)

        assert user.full_name is None or user.full_name == ""
        assert user.is_active is True  # 기본값
        assert user.is_superuser is False  # 기본값
        assert user.email_verified is False  # 기본값
        assert user.last_login is None  # 기본값

    @pytest.mark.unit
    def test_user_password_reset_fields(self, test_db_session):
        """Test password reset related fields"""
        reset_token = "reset_token_123"
        reset_expiry = datetime.utcnow() + timedelta(hours=1)

        user = User(
            email="reset@example.com",
            username="resetuser",
            hashed_password=get_password_hash("password123"),
            password_reset_token=reset_token,
            password_reset_expires=reset_expiry,
        )

        test_db_session.add(user)
        test_db_session.commit()
        test_db_session.refresh(user)

        assert user.password_reset_token == reset_token
        assert user.password_reset_expires == reset_expiry

    @pytest.mark.unit
    def test_user_verification_fields(self, test_db_session):
        """Test email verification related fields"""
        verification_token = "verify_token_123"

        user = User(
            email="verify@example.com",
            username="verifyuser",
            hashed_password=get_password_hash("password123"),
            email_verification_token=verification_token,
            email_verified=False,
        )

        test_db_session.add(user)
        test_db_session.commit()
        test_db_session.refresh(user)

        assert user.email_verification_token == verification_token
        assert user.email_verified is False

        # 이메일 인증 완료
        user.email_verified = True
        user.email_verification_token = None
        test_db_session.commit()
        test_db_session.refresh(user)

        assert user.email_verified is True
        assert user.email_verification_token is None

    @pytest.mark.unit
    def test_user_last_login(self, test_db_session, test_user):
        """Test last_login field update"""
        assert test_user.last_login is None

        # 로그인 시간 업데이트
        login_time = datetime.utcnow()
        test_user.last_login = login_time
        test_db_session.commit()
        test_db_session.refresh(test_user)

        assert test_user.last_login == login_time

    @pytest.mark.unit
    def test_user_profile_fields(self, test_db_session):
        """Test optional profile fields"""
        user = User(
            email="profile@example.com",
            username="profileuser",
            full_name="Profile User",
            hashed_password=get_password_hash("password123"),
            bio="This is my bio",
            profile_picture="https://example.com/avatar.jpg",
            phone_number="+1234567890",
            date_of_birth=datetime(1990, 1, 1).date(),
        )

        test_db_session.add(user)
        test_db_session.commit()
        test_db_session.refresh(user)

        assert user.bio == "This is my bio"
        assert user.profile_picture == "https://example.com/avatar.jpg"
        assert user.phone_number == "+1234567890"
        assert user.date_of_birth == datetime(1990, 1, 1).date()

    @pytest.mark.unit
    def test_user_query_filter(self, test_db_session, test_user, admin_user):
        """Test querying and filtering users"""
        # 활성 사용자만 조회
        active_users = test_db_session.query(User).filter(
            User.is_active == True
        ).all()
        assert len(active_users) == 2

        # 관리자만 조회
        admins = test_db_session.query(User).filter(
            User.is_superuser == True
        ).all()
        assert len(admins) == 1
        assert admins[0].id == admin_user.id

        # 이메일로 조회
        user = test_db_session.query(User).filter(
            User.email == test_user.email
        ).first()
        assert user.id == test_user.id

        # 생성일 기준 정렬
        users = test_db_session.query(User).order_by(
            User.created_at.desc()
        ).all()
        assert len(users) == 2