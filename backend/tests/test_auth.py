"""
Authentication system tests
"""

import pytest
from datetime import datetime, timedelta, timezone
from fastapi.testclient import TestClient
from jose import jwt

from app.main import app
from app.core.config import settings
from app.core.security import (
    create_access_token,
    create_refresh_token,
    verify_token,
    verify_password,
    get_password_hash,
    create_token_pair
)

client = TestClient(app)


class TestPasswordHashing:
    """Test password hashing functions"""

    def test_password_hash(self):
        """Test password hashing and verification"""
        password = "testpassword123"
        hashed = get_password_hash(password)

        # Hashed password should be different from plain
        assert hashed != password

        # Should verify correctly
        assert verify_password(password, hashed) is True

        # Wrong password should not verify
        assert verify_password("wrongpassword", hashed) is False

    def test_password_hash_uniqueness(self):
        """Test that same password generates different hashes"""
        password = "testpassword123"
        hash1 = get_password_hash(password)
        hash2 = get_password_hash(password)

        # Same password should generate different hashes (due to salt)
        assert hash1 != hash2

        # But both should verify correctly
        assert verify_password(password, hash1) is True
        assert verify_password(password, hash2) is True


class TestJWTTokens:
    """Test JWT token generation and verification"""

    def test_create_access_token(self):
        """Test access token creation"""
        user_id = "123"
        token = create_access_token(subject=user_id)

        # Token should be a non-empty string
        assert token
        assert isinstance(token, str)

        # Decode and verify token
        payload = jwt.decode(
            token,
            settings.JWT_SECRET_KEY,
            algorithms=[settings.ALGORITHM]
        )

        assert payload["sub"] == user_id
        assert payload["type"] == "access"
        assert "exp" in payload

    def test_create_refresh_token(self):
        """Test refresh token creation"""
        user_id = "123"
        token = create_refresh_token(subject=user_id)

        # Token should be a non-empty string
        assert token
        assert isinstance(token, str)

        # Decode and verify token
        payload = jwt.decode(
            token,
            settings.JWT_REFRESH_SECRET_KEY,
            algorithms=[settings.ALGORITHM]
        )

        assert payload["sub"] == user_id
        assert payload["type"] == "refresh"
        assert "exp" in payload
        assert "jti" in payload  # JWT ID for revocation

    def test_verify_access_token(self):
        """Test access token verification"""
        user_id = "123"
        token = create_access_token(subject=user_id)

        # Should verify successfully
        verified_id = verify_token(token, token_type="access")
        assert verified_id == user_id

        # Should fail with wrong token type
        verified_id = verify_token(token, token_type="refresh")
        assert verified_id is None

    def test_verify_refresh_token(self):
        """Test refresh token verification"""
        user_id = "123"
        token = create_refresh_token(subject=user_id)

        # Should verify successfully
        verified_id = verify_token(token, token_type="refresh")
        assert verified_id == user_id

        # Should fail with wrong token type
        verified_id = verify_token(token, token_type="access")
        assert verified_id is None

    def test_expired_token(self):
        """Test that expired tokens are rejected"""
        user_id = "123"
        # Create token that expires immediately
        token = create_access_token(
            subject=user_id,
            expires_delta=timedelta(seconds=-1)
        )

        # Should fail verification
        verified_id = verify_token(token, token_type="access")
        assert verified_id is None

    def test_invalid_token(self):
        """Test that invalid tokens are rejected"""
        # Malformed token
        verified_id = verify_token("invalid.token.here", token_type="access")
        assert verified_id is None

        # Token with wrong signature
        fake_token = jwt.encode(
            {"sub": "123", "type": "access"},
            "wrong-secret-key",
            algorithm=settings.ALGORITHM
        )
        verified_id = verify_token(fake_token, token_type="access")
        assert verified_id is None

    def test_create_token_pair(self):
        """Test token pair creation"""
        user_id = 123
        tokens = create_token_pair(user_id)

        assert "access_token" in tokens
        assert "refresh_token" in tokens
        assert tokens["token_type"] == "bearer"

        # Both tokens should be valid
        access_verified = verify_token(tokens["access_token"], token_type="access")
        refresh_verified = verify_token(tokens["refresh_token"], token_type="refresh")

        assert access_verified == str(user_id)
        assert refresh_verified == str(user_id)


class TestAuthEndpoints:
    """Test authentication endpoints"""

    def test_register_endpoint(self):
        """Test user registration"""
        response = client.post(
            "/api/v1/v1/auth/register",
            json={
                "email": "newuser@example.com",
                "username": "newuser",
                "password": "password123",
                "full_name": "New User"
            }
        )

        assert response.status_code == 201
        data = response.json()
        assert data["email"] == "newuser@example.com"
        assert data["username"] == "newuser"
        assert data["full_name"] == "New User"
        assert "id" in data
        assert "created_at" in data

    def test_login_endpoint(self):
        """Test login endpoint"""
        response = client.post(
            "/api/v1/v1/auth/login",
            json={
                "email": "test@example.com",
                "password": "testpassword"
            }
        )

        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data
        assert data["token_type"] == "bearer"

        # Verify tokens are valid
        access_verified = verify_token(data["access_token"], token_type="access")
        refresh_verified = verify_token(data["refresh_token"], token_type="refresh")
        assert access_verified is not None
        assert refresh_verified is not None

        # Check refresh token cookie is set
        assert "refresh_token" in response.cookies

    def test_login_invalid_credentials(self):
        """Test login with invalid credentials"""
        response = client.post(
            "/api/v1/v1/auth/login",
            json={
                "email": "test@example.com",
                "password": "wrongpassword"
            }
        )

        assert response.status_code == 401
        data = response.json()
        assert "detail" in data
        assert "이메일 또는 비밀번호가 올바르지 않습니다" in data["detail"]

    def test_get_current_user(self):
        """Test getting current user info"""
        # First login to get token
        login_response = client.post(
            "/api/v1/v1/auth/login",
            json={
                "email": "test@example.com",
                "password": "testpassword"
            }
        )
        token = login_response.json()["access_token"]

        # Get user info with token
        response = client.get(
            "/api/v1/v1/auth/me",
            headers={"Authorization": f"Bearer {token}"}
        )

        assert response.status_code == 200
        data = response.json()
        assert "id" in data
        assert "email" in data
        assert "username" in data

    def test_get_current_user_no_token(self):
        """Test getting current user without token"""
        response = client.get("/api/v1/v1/auth/me")

        assert response.status_code == 401
        data = response.json()
        assert "detail" in data
        assert "인증 정보가 없습니다" in data["detail"]

    def test_get_current_user_invalid_token(self):
        """Test getting current user with invalid token"""
        response = client.get(
            "/api/v1/v1/auth/me",
            headers={"Authorization": "Bearer invalid.token.here"}
        )

        assert response.status_code == 401
        data = response.json()
        assert "detail" in data
        assert "유효하지 않은 인증 토큰입니다" in data["detail"]

    def test_logout_endpoint(self):
        """Test logout endpoint"""
        # First login to get token
        login_response = client.post(
            "/api/v1/v1/auth/login",
            json={
                "email": "test@example.com",
                "password": "testpassword"
            }
        )
        token = login_response.json()["access_token"]

        # Logout
        response = client.post(
            "/api/v1/v1/auth/logout",
            headers={"Authorization": f"Bearer {token}"}
        )

        assert response.status_code == 200
        data = response.json()
        assert data["message"] == "로그아웃되었습니다"

        # Check refresh token cookie is deleted
        assert response.cookies.get("refresh_token") == '""'

    def test_refresh_token_endpoint(self):
        """Test token refresh endpoint"""
        # First login to get tokens
        login_response = client.post(
            "/api/v1/v1/auth/login",
            json={
                "email": "test@example.com",
                "password": "testpassword"
            }
        )
        refresh_token = login_response.json()["refresh_token"]

        # Refresh tokens
        response = client.post(
            "/api/v1/v1/auth/refresh",
            headers={"Authorization": f"Bearer {refresh_token}"}
        )

        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data
        assert data["token_type"] == "bearer"

        # New tokens should be different from old ones
        assert data["access_token"] != login_response.json()["access_token"]
        assert data["refresh_token"] != refresh_token

    def test_change_password_endpoint(self):
        """Test password change endpoint"""
        # First login to get token
        login_response = client.post(
            "/api/v1/v1/auth/login",
            json={
                "email": "test@example.com",
                "password": "testpassword"
            }
        )
        token = login_response.json()["access_token"]

        # Change password
        response = client.post(
            "/api/v1/v1/auth/change-password",
            json={
                "current_password": "testpassword",
                "new_password": "newpassword123"
            },
            headers={"Authorization": f"Bearer {token}"}
        )

        assert response.status_code == 200
        data = response.json()
        assert data["message"] == "비밀번호가 성공적으로 변경되었습니다"


class TestProtectedRoutes:
    """Test that routes are properly protected"""

    def test_protected_route_without_token(self):
        """Test accessing protected route without token"""
        response = client.post("/api/v1/v1/auth/change-password", json={
            "current_password": "old",
            "new_password": "new"
        })

        assert response.status_code == 401

    def test_protected_route_with_expired_token(self):
        """Test accessing protected route with expired token"""
        # Create expired token
        expired_token = create_access_token(
            subject="123",
            expires_delta=timedelta(seconds=-1)
        )

        response = client.get(
            "/api/v1/v1/auth/me",
            headers={"Authorization": f"Bearer {expired_token}"}
        )

        assert response.status_code == 401