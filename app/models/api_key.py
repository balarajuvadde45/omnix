"""
API Key model for third-party service credentials
"""

from sqlalchemy import Column, Integer, String, DateTime, Boolean
from datetime import datetime
from app.database import Base


class APIKey(Base):
    """API Key model for storing service credentials"""
    __tablename__ = "api_keys"
    
    id = Column(Integer, primary_key=True, index=True)
    service_name = Column(String(100), unique=True, index=True)
    api_key = Column(String(1000))
    is_active = Column(Boolean, default=True)
    last_used = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f"<APIKey {self.service_name}>"
