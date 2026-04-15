"""
Services routes - Service discovery endpoints
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.schemas.service import ServiceProvider
from app.database import get_db

router = APIRouter(prefix="/api/services", tags=["services"])


@router.get("/{service_type}")
async def search_services(
    service_type: str,
    location: str = "current",
    radius: int = 5000,
    db: Session = Depends(get_db)
):
    """Search for available services"""
    try:
        return {
            "services": [],
            "total": 0,
            "service_type": service_type
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/provider/{provider_id}", response_model=ServiceProvider)
async def get_service_provider(provider_id: int, db: Session = Depends(get_db)):
    """Get service provider details"""
    try:
        return {"id": provider_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/rate")
async def rate_service(
    provider_id: int,
    rating: float,
    comment: str = None,
    db: Session = Depends(get_db)
):
    """Rate a service"""
    try:
        return {"success": True, "rating": rating}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
