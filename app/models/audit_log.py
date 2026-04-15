"""
Audit Log model for tracking actions
"""

from sqlalchemy import Column, Integer, String, DateTime, Text, JSON, ForeignKey
from datetime import datetime
from app.database import Base


class AuditLog(Base):
    """Audit Log model for action tracking"""
    __tablename__ = "audit_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    action = Column(String(255))
    tool_used = Column(String(100), nullable=True)
    details = Column(JSON, default={})
    status = Column(String(50))  # success, error, pending
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    
    def __repr__(self):
        return f"<AuditLog {self.id}>"
