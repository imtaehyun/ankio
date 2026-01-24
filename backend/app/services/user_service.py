"""
User service for business logic related to user management
"""

from typing import Optional, List
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import or_
import secrets
import logging

from app.models.user import User
from app.schemas.user import (
    UserCreate,
    UserUpdate,
    UserProfileUpdate,
    PasswordResetRequest,
    PasswordResetConfirm,
)
from app.core.security import get_password_hash, verify_password
from app.core.config import settings

logger = logging.getLogger(__name__)


class UserService:
    """Service class for user-related operations"""

    def __init__(self, db: Session):
        """
        Initialize user service with database session

        Args:
            db: Database session
        """
        self.db = db

    def get_user_by_id(self, user_id: int) -> Optional[User]:
        """
        Get user by ID

        Args:
            user_id: User ID

        Returns:
            User object or None if not found
        """
        return self.db.query(User).filter(User.id == user_id).first()

    def get_user_by_email(self, email: str) -> Optional[User]:
        """
        Get user by email

        Args:
            email: User email

        Returns:
            User object or None if not found
        """
        return self.db.query(User).filter(User.email == email).first()

    def get_user_by_username(self, username: str) -> Optional[User]:
        """
        Get user by username

        Args:
            username: Username

        Returns:
            User object or None if not found
        """
        return self.db.query(User).filter(User.username == username).first()

    def get_users(
        self,
        skip: int = 0,
        limit: int = 100,
        is_active: Optional[bool] = None,
        is_superuser: Optional[bool] = None
    ) -> List[User]:
        """
        Get list of users with optional filtering

        Args:
            skip: Number of records to skip
            limit: Maximum number of records to return
            is_active: Filter by active status
            is_superuser: Filter by superuser status

        Returns:
            List of users
        """
        query = self.db.query(User)

        if is_active is not None:
            query = query.filter(User.is_active == is_active)

        if is_superuser is not None:
            query = query.filter(User.is_superuser == is_superuser)

        return query.offset(skip).limit(limit).all()

    def create_user(self, user_create: UserCreate) -> User:
        """
        Create a new user

        Args:
            user_create: User creation data

        Returns:
            Created user object

        Raises:
            ValueError: If email or username already exists
        """
        # Check if email or username already exists
        existing_user = self.db.query(User).filter(
            or_(User.email == user_create.email, User.username == user_create.username)
        ).first()

        if existing_user:
            if existing_user.email == user_create.email:
                raise ValueError("이미 등록된 이메일입니다")
            else:
                raise ValueError("이미 사용 중인 사용자명입니다")

        # Create new user
        hashed_password = get_password_hash(user_create.password)

        db_user = User(
            email=user_create.email,
            username=user_create.username,
            full_name=user_create.full_name,
            hashed_password=hashed_password,
            is_active=user_create.is_active,
            is_superuser=user_create.is_superuser,
        )

        # Generate email verification token
        db_user.email_verification_token = self._generate_token()
        db_user.email_verification_token_expires_at = datetime.utcnow() + timedelta(hours=24)

        self.db.add(db_user)
        self.db.commit()
        self.db.refresh(db_user)

        logger.info(f"Created new user: {db_user.email}")

        return db_user

    def update_user(self, user_id: int, user_update: UserUpdate) -> Optional[User]:
        """
        Update user information

        Args:
            user_id: User ID
            user_update: User update data

        Returns:
            Updated user object or None if not found

        Raises:
            ValueError: If email or username already exists for another user
        """
        db_user = self.get_user_by_id(user_id)
        if not db_user:
            return None

        # Check if new email or username conflicts with existing users
        update_data = user_update.model_dump(exclude_unset=True)

        if "email" in update_data:
            existing_user = self.db.query(User).filter(
                User.email == update_data["email"],
                User.id != user_id
            ).first()
            if existing_user:
                raise ValueError("이미 등록된 이메일입니다")

        if "username" in update_data:
            existing_user = self.db.query(User).filter(
                User.username == update_data["username"],
                User.id != user_id
            ).first()
            if existing_user:
                raise ValueError("이미 사용 중인 사용자명입니다")

        # Hash password if it's being updated
        if "password" in update_data:
            update_data["hashed_password"] = get_password_hash(update_data.pop("password"))

        # Update user fields
        for field, value in update_data.items():
            setattr(db_user, field, value)

        db_user.updated_at = datetime.utcnow()

        self.db.commit()
        self.db.refresh(db_user)

        logger.info(f"Updated user: {db_user.email}")

        return db_user

    def update_user_profile(self, user_id: int, profile_update: UserProfileUpdate) -> Optional[User]:
        """
        Update user profile information

        Args:
            user_id: User ID
            profile_update: Profile update data

        Returns:
            Updated user object or None if not found
        """
        db_user = self.get_user_by_id(user_id)
        if not db_user:
            return None

        # Update profile fields
        update_data = profile_update.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_user, field, value)

        db_user.updated_at = datetime.utcnow()

        self.db.commit()
        self.db.refresh(db_user)

        logger.info(f"Updated profile for user: {db_user.email}")

        return db_user

    def delete_user(self, user_id: int) -> bool:
        """
        Delete a user (soft delete by deactivating)

        Args:
            user_id: User ID

        Returns:
            True if successful, False if user not found
        """
        db_user = self.get_user_by_id(user_id)
        if not db_user:
            return False

        # Soft delete - just deactivate the user
        db_user.is_active = False
        db_user.updated_at = datetime.utcnow()

        self.db.commit()

        logger.info(f"Deactivated user: {db_user.email}")

        return True

    def hard_delete_user(self, user_id: int) -> bool:
        """
        Permanently delete a user from database

        Args:
            user_id: User ID

        Returns:
            True if successful, False if user not found
        """
        db_user = self.get_user_by_id(user_id)
        if not db_user:
            return False

        self.db.delete(db_user)
        self.db.commit()

        logger.warning(f"Permanently deleted user: {db_user.email}")

        return True

    def authenticate_user(self, email: str, password: str) -> Optional[User]:
        """
        Authenticate user with email and password

        Args:
            email: User email
            password: Plain text password

        Returns:
            User object if authentication successful, None otherwise
        """
        user = self.get_user_by_email(email)
        if not user:
            return None

        if not verify_password(password, user.hashed_password):
            return None

        if not user.is_active:
            return None

        return user

    def request_password_reset(self, email: str) -> Optional[str]:
        """
        Generate password reset token for user

        Args:
            email: User email

        Returns:
            Password reset token or None if user not found
        """
        user = self.get_user_by_email(email)
        if not user:
            return None

        # Generate reset token
        reset_token = self._generate_token()
        user.password_reset_token = reset_token
        user.password_reset_token_expires_at = datetime.utcnow() + timedelta(hours=1)

        self.db.commit()

        logger.info(f"Password reset requested for: {user.email}")

        return reset_token

    def reset_password(self, token: str, new_password: str) -> bool:
        """
        Reset user password with valid token

        Args:
            token: Password reset token
            new_password: New password

        Returns:
            True if successful, False if token invalid or expired
        """
        user = self.db.query(User).filter(
            User.password_reset_token == token,
            User.password_reset_token_expires_at > datetime.utcnow()
        ).first()

        if not user:
            return False

        # Update password
        user.hashed_password = get_password_hash(new_password)
        user.password_reset_token = None
        user.password_reset_token_expires_at = None
        user.updated_at = datetime.utcnow()

        self.db.commit()

        logger.info(f"Password reset completed for: {user.email}")

        return True

    def verify_email(self, token: str) -> bool:
        """
        Verify user email with token

        Args:
            token: Email verification token

        Returns:
            True if successful, False if token invalid or expired
        """
        user = self.db.query(User).filter(
            User.email_verification_token == token,
            User.email_verification_token_expires_at > datetime.utcnow()
        ).first()

        if not user:
            return False

        # Mark email as verified
        user.email_verified = True
        user.email_verification_token = None
        user.email_verification_token_expires_at = None
        user.updated_at = datetime.utcnow()

        self.db.commit()

        logger.info(f"Email verified for: {user.email}")

        return True

    def resend_verification_email(self, user_id: int) -> Optional[str]:
        """
        Generate new email verification token

        Args:
            user_id: User ID

        Returns:
            New verification token or None if user not found or already verified
        """
        user = self.get_user_by_id(user_id)
        if not user or user.email_verified:
            return None

        # Generate new verification token
        user.email_verification_token = self._generate_token()
        user.email_verification_token_expires_at = datetime.utcnow() + timedelta(hours=24)

        self.db.commit()

        logger.info(f"Resent email verification for: {user.email}")

        return user.email_verification_token

    def change_password(self, user_id: int, current_password: str, new_password: str) -> bool:
        """
        Change user password

        Args:
            user_id: User ID
            current_password: Current password
            new_password: New password

        Returns:
            True if successful, False if current password incorrect
        """
        user = self.get_user_by_id(user_id)
        if not user:
            return False

        # Verify current password
        if not verify_password(current_password, user.hashed_password):
            return False

        # Update password
        user.hashed_password = get_password_hash(new_password)
        user.updated_at = datetime.utcnow()

        self.db.commit()

        logger.info(f"Password changed for: {user.email}")

        return True

    def _generate_token(self) -> str:
        """
        Generate a secure random token

        Returns:
            32 character hex token
        """
        return secrets.token_hex(16)