"""
API routes package - Import all routes here
"""

from fastapi import APIRouter
from app.api import agent, users, services, bookings, health

# Create main router
router = APIRouter()

# Include all route modules
router.include_router(agent.router)
router.include_router(users.router)
router.include_router(services.router)
router.include_router(bookings.router)
router.include_router(health.router)

__all__ = ["router"]
