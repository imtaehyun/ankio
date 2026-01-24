"""
User management CRUD endpoints
"""

from typing import Annotated, List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.core.dependencies import (
    get_db,
    get_current_user,
    get_current_active_user,
    get_current_superuser
)
from app.models.user import User
from app.schemas.user import (
    User as UserSchema,
    UserCreate,
    UserUpdate,
    UserProfile,
    UserProfileUpdate,
    PasswordResetRequest,
    PasswordResetConfirm,
    EmailVerificationRequest
)
from app.schemas.auth import MessageResponse
from app.services.user_service import UserService
from app.services.email_service import EmailService

router = APIRouter()


@router.get("/", response_model=List[UserSchema])
async def list_users(
    current_user: Annotated[User, Depends(get_current_superuser)],
    skip: int = Query(0, ge=0, description="Number of users to skip"),
    limit: int = Query(100, ge=1, le=100, description="Number of users to return"),
    is_active: Optional[bool] = Query(None, description="Filter by active status"),
    is_superuser: Optional[bool] = Query(None, description="Filter by superuser status"),
    db: Session = Depends(get_db)
) -> List[UserSchema]:
    """
    Get list of all users (admin only)

    **Required permissions**: Superuser

    **Query parameters**:
    - **skip**: Number of records to skip (default: 0)
    - **limit**: Maximum number of records to return (default: 100, max: 100)
    - **is_active**: Filter by active status (optional)
    - **is_superuser**: Filter by superuser status (optional)
    """
    user_service = UserService(db)
    users = user_service.get_users(skip, limit, is_active, is_superuser)
    return users


@router.get("/me", response_model=UserProfile)
async def get_current_user_profile(
    current_user: Annotated[User, Depends(get_current_active_user)]
) -> UserProfile:
    """
    Get current user's profile

    **Required permissions**: Authenticated user
    """
    return UserProfile.model_validate(current_user)


@router.get("/{user_id}", response_model=UserProfile)
async def get_user_by_id(
    user_id: int,
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Session = Depends(get_db)
) -> UserProfile:
    """
    Get user profile by ID

    **Required permissions**: Authenticated user

    **Path parameters**:
    - **user_id**: Target user's ID
    """
    user_service = UserService(db)
    user = user_service.get_user_by_id(user_id)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="사용자를 찾을 수 없습니다"
        )

    return UserProfile.model_validate(user)


@router.post("/", response_model=UserSchema, status_code=status.HTTP_201_CREATED)
async def create_user(
    user_data: UserCreate,
    current_user: Annotated[User, Depends(get_current_superuser)],
    db: Session = Depends(get_db)
) -> UserSchema:
    """
    Create a new user (admin only)

    **Required permissions**: Superuser

    **Request body**:
    - **email**: User's email address (unique)
    - **username**: Username (unique, 3-50 characters)
    - **password**: Password (min 8 characters)
    - **full_name**: Full name (optional)
    - **is_active**: Whether user is active (default: true)
    - **is_superuser**: Whether user is superuser (default: false)
    """
    user_service = UserService(db)
    email_service = EmailService()

    try:
        # Create user
        new_user = user_service.create_user(user_data)

        # Send verification email
        if new_user.email_verification_token:
            email_service.send_verification_email(
                new_user.email,
                new_user.username,
                new_user.email_verification_token
            )

        # Send welcome email
        email_service.send_welcome_email(new_user.email, new_user.username)

        return UserSchema.model_validate(new_user)

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.put("/me", response_model=UserSchema)
async def update_current_user(
    user_update: UserUpdate,
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Session = Depends(get_db)
) -> UserSchema:
    """
    Update current user's information

    **Required permissions**: Authenticated user

    **Request body** (all fields optional):
    - **email**: New email address
    - **username**: New username
    - **full_name**: New full name
    - **password**: New password
    """
    user_service = UserService(db)

    try:
        updated_user = user_service.update_user(current_user.id, user_update)

        if not updated_user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="사용자를 찾을 수 없습니다"
            )

        return UserSchema.model_validate(updated_user)

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.patch("/me/profile", response_model=UserProfile)
async def update_current_user_profile(
    profile_update: UserProfileUpdate,
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Session = Depends(get_db)
) -> UserProfile:
    """
    Update current user's profile

    **Required permissions**: Authenticated user

    **Request body** (all fields optional):
    - **full_name**: Full name (max 100 characters)
    - **avatar_url**: Avatar URL (max 500 characters)
    - **bio**: Biography (max 1000 characters)
    - **phone**: Phone number (numeric with optional + and -)
    - **location**: Location (max 100 characters)
    """
    user_service = UserService(db)

    updated_user = user_service.update_user_profile(current_user.id, profile_update)

    if not updated_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="사용자를 찾을 수 없습니다"
        )

    return UserProfile.model_validate(updated_user)


@router.put("/{user_id}", response_model=UserSchema)
async def update_user_by_admin(
    user_id: int,
    user_update: UserUpdate,
    current_user: Annotated[User, Depends(get_current_superuser)],
    db: Session = Depends(get_db)
) -> UserSchema:
    """
    Update any user's information (admin only)

    **Required permissions**: Superuser

    **Path parameters**:
    - **user_id**: Target user's ID

    **Request body** (all fields optional):
    - **email**: New email address
    - **username**: New username
    - **full_name**: New full name
    - **password**: New password
    """
    user_service = UserService(db)

    try:
        updated_user = user_service.update_user(user_id, user_update)

        if not updated_user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="사용자를 찾을 수 없습니다"
            )

        return UserSchema.model_validate(updated_user)

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.delete("/me", response_model=MessageResponse)
async def delete_current_user(
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Session = Depends(get_db)
) -> MessageResponse:
    """
    Delete (deactivate) current user's account

    **Required permissions**: Authenticated user

    This performs a soft delete - the account is deactivated but not removed from database.
    """
    user_service = UserService(db)
    email_service = EmailService()

    success = user_service.delete_user(current_user.id)

    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="사용자를 찾을 수 없습니다"
        )

    # Send account deletion confirmation email
    email_service.send_account_deleted_email(current_user.email, current_user.username)

    return MessageResponse(message="계정이 비활성화되었습니다")


@router.delete("/{user_id}", response_model=MessageResponse)
async def delete_user_by_admin(
    user_id: int,
    permanent: bool = Query(False, description="Permanently delete user (cannot be undone)"),
    current_user: Annotated[User, Depends(get_current_superuser)],
    db: Session = Depends(get_db)
) -> MessageResponse:
    """
    Delete a user (admin only)

    **Required permissions**: Superuser

    **Path parameters**:
    - **user_id**: Target user's ID

    **Query parameters**:
    - **permanent**: If true, permanently delete user. If false, soft delete (deactivate).
    """
    user_service = UserService(db)

    # Get user info before deletion for email
    user = user_service.get_user_by_id(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="사용자를 찾을 수 없습니다"
        )

    if permanent:
        success = user_service.hard_delete_user(user_id)
        message = "사용자가 영구적으로 삭제되었습니다"
    else:
        success = user_service.delete_user(user_id)
        message = "사용자가 비활성화되었습니다"

    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="사용자를 찾을 수 없습니다"
        )

    return MessageResponse(message=message)


@router.post("/password-reset/request", response_model=MessageResponse)
async def request_password_reset(
    request_data: PasswordResetRequest,
    db: Session = Depends(get_db)
) -> MessageResponse:
    """
    Request password reset email

    **Request body**:
    - **email**: Email address of the account to reset password for
    """
    user_service = UserService(db)
    email_service = EmailService()

    # Get user by email
    user = user_service.get_user_by_email(request_data.email)

    # Always return success message to prevent email enumeration
    if user:
        reset_token = user_service.request_password_reset(request_data.email)
        if reset_token:
            email_service.send_password_reset_email(
                user.email,
                user.username,
                reset_token
            )

    return MessageResponse(
        message="비밀번호 재설정 이메일이 전송되었습니다. 이메일을 확인해주세요."
    )


@router.post("/password-reset/confirm", response_model=MessageResponse)
async def confirm_password_reset(
    reset_data: PasswordResetConfirm,
    db: Session = Depends(get_db)
) -> MessageResponse:
    """
    Confirm password reset with token

    **Request body**:
    - **token**: Password reset token from email
    - **new_password**: New password (min 8 characters)
    """
    user_service = UserService(db)

    success = user_service.reset_password(reset_data.token, reset_data.new_password)

    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="유효하지 않거나 만료된 토큰입니다"
        )

    return MessageResponse(message="비밀번호가 성공적으로 재설정되었습니다")


@router.post("/email/verify", response_model=MessageResponse)
async def verify_email(
    verification_data: EmailVerificationRequest,
    db: Session = Depends(get_db)
) -> MessageResponse:
    """
    Verify email address with token

    **Request body**:
    - **token**: Email verification token from email
    """
    user_service = UserService(db)

    success = user_service.verify_email(verification_data.token)

    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="유효하지 않거나 만료된 토큰입니다"
        )

    return MessageResponse(message="이메일이 성공적으로 인증되었습니다")


@router.post("/email/resend-verification", response_model=MessageResponse)
async def resend_verification_email(
    current_user: Annotated[User, Depends(get_current_active_user)],
    db: Session = Depends(get_db)
) -> MessageResponse:
    """
    Resend email verification email

    **Required permissions**: Authenticated user
    """
    user_service = UserService(db)
    email_service = EmailService()

    if current_user.email_verified:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="이메일이 이미 인증되었습니다"
        )

    new_token = user_service.resend_verification_email(current_user.id)

    if not new_token:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="인증 이메일을 전송할 수 없습니다"
        )

    email_service.send_verification_email(
        current_user.email,
        current_user.username,
        new_token
    )

    return MessageResponse(message="인증 이메일이 재전송되었습니다")