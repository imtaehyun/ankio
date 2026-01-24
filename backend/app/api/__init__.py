"""
API router aggregation
"""

from fastapi import APIRouter

from app.api import items, users
from app.api.v1 import api_v1_router

api_router = APIRouter()

# Include v1 API routers (with authentication)
api_router.include_router(api_v1_router, prefix="/v1")

# Include all API routers
api_router.include_router(items.router, prefix="/items", tags=["items"])
api_router.include_router(users.router, prefix="/users", tags=["users"])