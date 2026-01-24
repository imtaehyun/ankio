"""
Schema validation tests
"""

import pytest
from datetime import datetime
from pydantic import ValidationError

from app.schemas.user import (
    UserBase,
    UserCreate,
    UserUpdate,
    UserInDB,
    UserResponse,
    UserList
)
from app.schemas.auth import (
    Token,
    TokenData,
    LoginRequest,
    RegisterRequest,
    PasswordChangeRequest,
    PasswordResetRequest,
    EmailVerificationRequest
)


class TestUserSchemas:
    """Test user schemas"""

    @pytest.mark.unit
    def test_user_base_schema(self):
        """Test UserBase schema validation"""
        user_data = {
            "email": "test@example.com",
            "username": "testuser",
            "full_name": "Test User"
        }

        user = UserBase(**user_data)

        assert user.email == "test@example.com"
        assert user.username == "testuser"
        assert user.full_name == "Test User"

    @pytest.mark.unit
    def test_user_base_email_validation(self):
        """Test email validation in UserBase"""
        with pytest.raises(ValidationError) as exc_info:
            UserBase(
                email="invalid-email",
                username="testuser",
                full_name="Test User"
            )

        errors = exc_info.value.errors()
        assert any(error["type"] == "value_error" for error in errors)

    @pytest.mark.unit
    def test_user_create_schema(self):
        """Test UserCreate schema"""
        user_data = {
            "email": "new@example.com",
            "username": "newuser",
            "password": "password123",
            "full_name": "New User"
        }

        user = UserCreate(**user_data)

        assert user.email == "new@example.com"
        assert user.username == "newuser"
        assert user.password == "password123"
        assert user.full_name == "New User"

    @pytest.mark.unit
    def test_user_create_password_validation(self):
        """Test password validation in UserCreate"""
        with pytest.raises(ValidationError) as exc_info:
            UserCreate(
                email="test@example.com",
                username="testuser",
                password="short",  # 너무 짧은 비밀번호
                full_name="Test User"
            )

        errors = exc_info.value.errors()
        assert len(errors) > 0

    @pytest.mark.unit
    def test_user_update_schema(self):
        """Test UserUpdate schema with partial data"""
        # 일부 필드만 업데이트
        update_data = {
            "full_name": "Updated Name"
        }

        user_update = UserUpdate(**update_data)

        assert user_update.full_name == "Updated Name"
        assert user_update.username is None
        assert user_update.email is None

    @pytest.mark.unit
    def test_user_update_all_fields(self):
        """Test UserUpdate with all fields"""
        update_data = {
            "email": "updated@example.com",
            "username": "updateduser",
            "full_name": "Updated User",
            "bio": "Updated bio",
            "profile_picture": "https://example.com/new.jpg"
        }

        user_update = UserUpdate(**update_data)

        assert user_update.email == "updated@example.com"
        assert user_update.username == "updateduser"
        assert user_update.full_name == "Updated User"
        assert user_update.bio == "Updated bio"
        assert user_update.profile_picture == "https://example.com/new.jpg"

    @pytest.mark.unit
    def test_user_response_schema(self):
        """Test UserResponse schema"""
        response_data = {
            "id": 1,
            "email": "test@example.com",
            "username": "testuser",
            "full_name": "Test User",
            "is_active": True,
            "is_superuser": False,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }

        user_response = UserResponse(**response_data)

        assert user_response.id == 1
        assert user_response.email == "test@example.com"
        assert user_response.is_active is True
        assert user_response.is_superuser is False
        assert isinstance(user_response.created_at, datetime)

    @pytest.mark.unit
    def test_user_list_schema(self):
        """Test UserList schema for pagination"""
        list_data = {
            "items": [
                {
                    "id": 1,
                    "email": "user1@example.com",
                    "username": "user1",
                    "full_name": "User 1",
                    "is_active": True,
                    "is_superuser": False,
                    "created_at": datetime.utcnow(),
                    "updated_at": datetime.utcnow()
                },
                {
                    "id": 2,
                    "email": "user2@example.com",
                    "username": "user2",
                    "full_name": "User 2",
                    "is_active": True,
                    "is_superuser": False,
                    "created_at": datetime.utcnow(),
                    "updated_at": datetime.utcnow()
                }
            ],
            "total": 2,
            "page": 1,
            "per_page": 10
        }

        user_list = UserList(**list_data)

        assert len(user_list.items) == 2
        assert user_list.total == 2
        assert user_list.page == 1
        assert user_list.per_page == 10


class TestAuthSchemas:
    """Test authentication schemas"""

    @pytest.mark.unit
    def test_token_schema(self):
        """Test Token schema"""
        token_data = {
            "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
            "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
            "token_type": "bearer"
        }

        token = Token(**token_data)

        assert token.access_token == "eyJ0eXAiOiJKV1QiLCJhbGc..."
        assert token.refresh_token == "eyJ0eXAiOiJKV1QiLCJhbGc..."
        assert token.token_type == "bearer"

    @pytest.mark.unit
    def test_token_data_schema(self):
        """Test TokenData schema"""
        data = {
            "user_id": "123",
            "username": "testuser"
        }

        token_data = TokenData(**data)

        assert token_data.user_id == "123"
        assert token_data.username == "testuser"

    @pytest.mark.unit
    def test_login_request_schema(self):
        """Test LoginRequest schema"""
        login_data = {
            "email": "test@example.com",
            "password": "password123"
        }

        login_request = LoginRequest(**login_data)

        assert login_request.email == "test@example.com"
        assert login_request.password == "password123"

    @pytest.mark.unit
    def test_login_request_invalid_email(self):
        """Test LoginRequest with invalid email"""
        with pytest.raises(ValidationError):
            LoginRequest(
                email="invalid-email",
                password="password123"
            )

    @pytest.mark.unit
    def test_register_request_schema(self):
        """Test RegisterRequest schema"""
        register_data = {
            "email": "new@example.com",
            "username": "newuser",
            "password": "password123",
            "full_name": "New User"
        }

        register_request = RegisterRequest(**register_data)

        assert register_request.email == "new@example.com"
        assert register_request.username == "newuser"
        assert register_request.password == "password123"
        assert register_request.full_name == "New User"

    @pytest.mark.unit
    def test_register_request_password_confirmation(self):
        """Test RegisterRequest with password confirmation"""
        register_data = {
            "email": "new@example.com",
            "username": "newuser",
            "password": "password123",
            "password_confirmation": "password123",
            "full_name": "New User"
        }

        register_request = RegisterRequest(**register_data)

        assert register_request.password == register_request.password_confirmation

    @pytest.mark.unit
    def test_password_change_request_schema(self):
        """Test PasswordChangeRequest schema"""
        change_data = {
            "current_password": "oldpassword",
            "new_password": "newpassword123"
        }

        change_request = PasswordChangeRequest(**change_data)

        assert change_request.current_password == "oldpassword"
        assert change_request.new_password == "newpassword123"

    @pytest.mark.unit
    def test_password_change_weak_password(self):
        """Test PasswordChangeRequest with weak password"""
        with pytest.raises(ValidationError):
            PasswordChangeRequest(
                current_password="oldpassword",
                new_password="123"  # 너무 약한 비밀번호
            )

    @pytest.mark.unit
    def test_password_reset_request_schema(self):
        """Test PasswordResetRequest schema"""
        reset_data = {
            "email": "test@example.com"
        }

        reset_request = PasswordResetRequest(**reset_data)

        assert reset_request.email == "test@example.com"

    @pytest.mark.unit
    def test_email_verification_request_schema(self):
        """Test EmailVerificationRequest schema"""
        verification_data = {
            "token": "verification_token_123"
        }

        verification_request = EmailVerificationRequest(**verification_data)

        assert verification_request.token == "verification_token_123"

    @pytest.mark.unit
    def test_schema_json_serialization(self):
        """Test schema JSON serialization"""
        user = UserResponse(
            id=1,
            email="test@example.com",
            username="testuser",
            full_name="Test User",
            is_active=True,
            is_superuser=False,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )

        json_data = user.model_dump_json()
        assert isinstance(json_data, str)
        assert "test@example.com" in json_data

    @pytest.mark.unit
    def test_schema_dict_conversion(self):
        """Test schema to dict conversion"""
        user = UserBase(
            email="test@example.com",
            username="testuser",
            full_name="Test User"
        )

        user_dict = user.model_dump()

        assert isinstance(user_dict, dict)
        assert user_dict["email"] == "test@example.com"
        assert user_dict["username"] == "testuser"
        assert user_dict["full_name"] == "Test User"