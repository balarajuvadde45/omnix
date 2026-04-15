"""
Booking model for service reservations
"""

from sqlalchemy import Column, Integer, String, DateTime, Text, JSON, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class Booking(Base):
    """Booking model for service bookings"""
    __tablename__ = "bookings"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True)
    service_type = Column(String(100))  # 'plumber', 'pizza', 'taxi', etc.
    service_provider = Column(String(255))
    service_details = Column(JSON)
    status = Column(String(50), default="pending")  # pending, confirmed, completed, cancelled
    scheduled_at = Column(DateTime, nullable=True)
    confirmed_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="bookings")
    
    def __repr__(self):
        return f"<Booking {self.id}>"
