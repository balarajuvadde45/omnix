"""
Booking schema models
"""

from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime


class BookingCreate(BaseModel):
    service_type: str
    service_provider: str
    service_details: Dict[str, Any]


class BookingUpdate(BaseModel):
    status: Optional[str] = None
    notes: Optional[str] = None
    scheduled_at: Optional[datetime] = None


class Booking(BaseModel):
    id: int
    user_id: int
    service_type: str
    service_provider: str
    service_details: Dict[str, Any]
    status: str
    scheduled_at: Optional[datetime]
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True
