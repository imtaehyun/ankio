"""
API router aggregation
"""

from fastapi import APIRouter

from app.api import items, users

api_router = APIRouter()

# Include all API routers
api_router.include_router(items.router, prefix="/items", tags=["items"])
api_router.include_router(users.router, prefix="/users", tags=["users"])