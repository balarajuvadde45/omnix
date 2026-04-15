"""
Service Provider model for caching service data
"""

from sqlalchemy import Column, Integer, String, DateTime, Float, JSON
from datetime import datetime
from app.database import Base


class ServiceProvider(Base):
    """Service Provider model for caching"""
    __tablename__ = "service_providers"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), index=True)
    service_type = Column(String(100), index=True)
    location = Column(String(255))
    latitude = Column(Float)
    longitude = Column(Float)
    phone = Column(String(20))
    email = Column(String(255), nullable=True)
    rating = Column(Float, nullable=True)
    reviews_count = Column(Integer, default=0)
    details = Column(JSON, default={})
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f"<ServiceProvider {self.name}>"
