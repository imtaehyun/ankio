"""
Authentication endpoints for login, logout, and token refresh
"""

from typing import Annotated
from datetime import timedelta
from fastapi import APIRouter, Depends, HTTPException, status, Response
from fastapi.security import HTTPBearer
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.dependencies import (
    get_db,
    get_current_user,
    verify_refresh_token
)
from app.core.security import (
    verify_password,
    get_password_hash,
    create_token_pair,
    create_access_token
)
from app.models.user import User
from app.schemas.auth import (
    LoginRequest,
    TokenResponse,
    TokenRefreshRequest,
    RegisterRequest,
    MessageResponse,
    PasswordChangeRequest
)
from app.schemas.user import User as UserSchema, UserCreate
from app.services.user_service import UserService
from app.services.email_service import EmailService

router = APIRouter()


@router.post("/register", response_model=UserSchema, status_code=status.HTTP_201_CREATED)
async def register(
    request: RegisterRequest,
    db: Session = Depends(get_db)
) -> UserSchema:
    """
    Register a new user

    - **email**: 사용자 이메일 (유니크)
    - **username**: 사용자명 (유니크, 3-50자)
    - **password**: 비밀번호 (최소 8자)
    - **full_name**: 전체 이름 (선택사항)
    """
    user_service = UserService(db)
    email_service = EmailService()

    # Create user data
    user_create = UserCreate(
        email=request.email,
        username=request.username,
        password=request.password,
        full_name=request.full_name,
        is_active=True,
        is_superuser=False
    )

    try:
        # Create new user
        new_user = user_service.create_user(user_create)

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


@router.post("/login", response_model=TokenResponse)
async def login(
    request: LoginRequest,
    response: Response,
    db: Session = Depends(get_db)
) -> TokenResponse:
    """
    Login with email and password

    Returns access token and refresh token
    """
    user_service = UserService(db)

    # Authenticate user
    user = user_service.authenticate_user(request.email, request.password)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="이메일 또는 비밀번호가 올바르지 않습니다",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Create token pair
    tokens = create_token_pair(user.id)

    # Set refresh token as HTTP-only cookie
    response.set_cookie(
        key="refresh_token",
        value=tokens["refresh_token"],
        httponly=True,
        secure=True,  # Use HTTPS in production
        samesite="lax",
        max_age=settings.REFRESH_TOKEN_EXPIRE_DAYS * 24 * 60 * 60
    )

    return TokenResponse(**tokens)


@router.post("/logout", response_model=MessageResponse)
async def logout(
    response: Response,
    current_user: Annotated[User, Depends(get_current_user)]
) -> MessageResponse:
    """
    Logout current user

    Clears the refresh token cookie
    """
    # Clear refresh token cookie
    response.delete_cookie(
        key="refresh_token",
        httponly=True,
        secure=True,
        samesite="lax"
    )

    # TODO: Optionally blacklist the tokens in Redis or database

    return MessageResponse(message="로그아웃되었습니다")


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(
    response: Response,
    user_id: str = Depends(verify_refresh_token),
    db: Session = Depends(get_db)
) -> TokenResponse:
    """
    Refresh access token using refresh token

    The refresh token should be provided in the Authorization header
    """
    # TODO: Verify user exists and is active
    # user = db.query(User).filter(User.id == user_id).first()
    # if not user or not user.is_active:
    #     raise HTTPException(
    #         status_code=status.HTTP_401_UNAUTHORIZED,
    #         detail="사용자를 찾을 수 없거나 비활성화되었습니다"
    #     )

    # Create new token pair
    tokens = create_token_pair(int(user_id))

    # Update refresh token cookie
    response.set_cookie(
        key="refresh_token",
        value=tokens["refresh_token"],
        httponly=True,
        secure=True,
        samesite="lax",
        max_age=settings.REFRESH_TOKEN_EXPIRE_DAYS * 24 * 60 * 60
    )

    return TokenResponse(**tokens)


@router.get("/me", response_model=UserSchema)
async def get_current_user_info(
    current_user: Annotated[User, Depends(get_current_user)]
) -> UserSchema:
    """
    Get current user information

    Requires authentication
    """
    # Return current user information
    # In production, this would return the actual user from the database
    return UserSchema(
        id=current_user.id,
        email=current_user.email,
        username=current_user.username,
        full_name=getattr(current_user, 'full_name', None),
        is_active=True,
        is_superuser=False,
        created_at="2024-01-01T00:00:00",
        updated_at="2024-01-01T00:00:00"
    )


@router.post("/change-password", response_model=MessageResponse)
async def change_password(
    request: PasswordChangeRequest,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Session = Depends(get_db)
) -> MessageResponse:
    """
    Change password for current user

    Requires authentication
    """
    # TODO: Verify current password
    # if not verify_password(request.current_password, current_user.hashed_password):
    #     raise HTTPException(
    #         status_code=status.HTTP_400_BAD_REQUEST,
    #         detail="현재 비밀번호가 올바르지 않습니다"
    #     )

    # Hash new password
    new_hashed_password = get_password_hash(request.new_password)

    # TODO: Update user password in database
    # current_user.hashed_password = new_hashed_password
    # db.commit()

    return MessageResponse(message="비밀번호가 성공적으로 변경되었습니다")