"""
Conversation and Message schema models
"""

from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime


class MessageCreate(BaseModel):
    role: str
    content: str
    metadata: Optional[Dict[str, Any]] = None


class Message(MessageCreate):
    id: int
    conversation_id: int
    tools_used: List[str]
    created_at: datetime
    
    class Config:
        from_attributes = True


class ConversationCreate(BaseModel):
    title: Optional[str] = None
    user_id: int


class ConversationUpdate(BaseModel):
    title: Optional[str] = None
    summary: Optional[str] = None


class Conversation(BaseModel):
    id: int
    user_id: int
    title: Optional[str]
    summary: Optional[str]
    created_at: datetime
    updated_at: datetime
    messages: List[Message] = []
    
    class Config:
        from_attributes = True


class ChatRequest(BaseModel):
    """Request to chat with Omnix agent"""
    message: str
    conversation_id: Optional[int] = None
    context: Optional[Dict[str, Any]] = None


class ChatResponse(BaseModel):
    """Response from Omnix agent"""
    conversation_id: int
    message_id: int
    response: str
    tools_used: List[str]
    next_steps: Optional[List[str]] = None
    data: Optional[Dict[str, Any]] = None
