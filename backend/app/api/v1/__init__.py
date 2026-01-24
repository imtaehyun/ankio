"""
API v1 router aggregation
"""

from fastapi import APIRouter

from app.api.v1.endpoints import auth, users

api_v1_router = APIRouter()

# Include authentication endpoints
api_v1_router.include_router(auth.router, prefix="/auth", tags=["authentication"])

# Include user management endpoints
api_v1_router.include_router(users.router, prefix="/users", tags=["users"])