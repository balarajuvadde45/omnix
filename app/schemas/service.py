"""
Service and Tool schema models
"""

from pydantic import BaseModel
from typing import Optional, Dict, Any, List
from datetime import datetime


class ServiceProviderBase(BaseModel):
    name: str
    service_type: str
    location: str
    phone: str


class ServiceProvider(ServiceProviderBase):
    id: int
    latitude: float
    longitude: float
    rating: Optional[float]
    reviews_count: int
    details: Dict[str, Any]
    
    class Config:
        from_attributes = True


class ToolRequest(BaseModel):
    """Request to use a specific tool"""
    tool_name: str
    parameters: Dict[str, Any]


class ToolResponse(BaseModel):
    """Response from tool execution"""
    success: bool
    data: Optional[Dict[str, Any]] = None
    error: Optional[str] = None


class AgentState(BaseModel):
    """Current state of the agent"""
    conversation_id: int
    current_task: Optional[str]
    step: int
    total_steps: int
    tools_used: List[str]
    context: Dict[str, Any]


class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    username: Optional[str] = None


class AuditLog(BaseModel):
    id: int
    user_id: Optional[int]
    action: str
    tool_used: Optional[str]
    status: str
    created_at: datetime
    
    class Config:
        from_attributes = True
