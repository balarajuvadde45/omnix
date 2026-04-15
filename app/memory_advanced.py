"""
Advanced Memory System - Long-term and Short-term Memory for Omnix Agent
Stores in PostgreSQL and Redis for fast access
"""

import logging
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any
from sqlalchemy import Column, Integer, String, DateTime, Text, JSON, ForeignKey, create_engine
from sqlalchemy.orm import relationship
from app.database_advanced import Base, SessionLocal
from app.cache_advanced import get_cache
import json

logger = logging.getLogger(__name__)


class UserMemory(Base):
    """User long-term memory stored in PostgreSQL"""
    __tablename__ = "user_memory"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, index=True, nullable=False)
    memory_type = Column(String(50))  # "preference", "skill", "context", "history"
    key = Column(String(255), index=True)
    value = Column(Text)
    meta = Column(JSON, default={})
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_accessed = Column(DateTime, default=datetime.utcnow)
    access_count = Column(Integer, default=0)
    
    def __repr__(self):
        return f"<UserMemory user_id={self.user_id} type={self.memory_type} key={self.key}>"


class ConversationMemory(Base):
    """Conversation/context memory"""
    __tablename__ = "conversation_memory"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, index=True, nullable=False)
    conversation_id = Column(String(255), index=True)
    role = Column(String(50))  # "user", "assistant", "system"
    content = Column(Text)
    summary = Column(Text, nullable=True)  # For context compression
    embedding = Column(Text, nullable=True)  # For vector search potential
    created_at = Column(DateTime, default=datetime.utcnow)
    is_important = Column(Integer, default=0)  # Flag for important messages
    
    def __repr__(self):
        return f"<ConversationMemory conversation_id={self.conversation_id} role={self.role}>"


class ToolCallMemory(Base):
    """History of tool calls for learning"""
    __tablename__ = "tool_call_memory"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, index=True, nullable=False)
    tool_name = Column(String(100), index=True)
    parameters = Column(JSON)
    result = Column(JSON)
    success = Column(Integer, default=1)
    duration_ms = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f"<ToolCallMemory tool={self.tool_name} success={self.success}>"


class AdvancedMemorySystem:
    """Advanced memory management system"""
    
    def __init__(self):
        """Initialize memory system"""
        self.cache = get_cache()
        logger.info("✅ Memory system initialized")
    
    # ============= Long-term Memory Methods =============
    
    def store_long_term_memory(
        self,
        user_id: int,
        memory_type: str,
        key: str,
        value: Any,
        metadata: Optional[Dict] = None,
    ) -> bool:
        """Store long-term memory in PostgreSQL"""
        try:
            db = SessionLocal()
            
            # Check if exists
            existing = db.query(UserMemory).filter(
                UserMemory.user_id == user_id,
                UserMemory.memory_type == memory_type,
                UserMemory.key == key,
            ).first()
            
            if existing:
                existing.value = json.dumps(value) if not isinstance(value, str) else value
                existing.meta = metadata or {}
                existing.updated_at = datetime.utcnow()
            else:
                memory = UserMemory(
                    user_id=user_id,
                    memory_type=memory_type,
                    key=key,
                    value=json.dumps(value) if not isinstance(value, str) else value,
                    meta=metadata or {},
                )
                db.add(memory)
            
            db.commit()
            db.close()
            
            # Also cache in Redis for fast access
            self.cache.set_memory(user_id, f"{memory_type}:{key}", value)
            
            return True
        except Exception as e:
            logger.error(f"Error storing long-term memory: {e}")
            return False
    
    def retrieve_long_term_memory(
        self,
        user_id: int,
        memory_type: str,
        key: Optional[str] = None,
    ) -> Optional[Any]:
        """Retrieve long-term memory"""
        try:
            # Try cache first
            if key:
                cached = self.cache.get_memory(user_id, f"{memory_type}:{key}")
                if cached:
                    return cached
            
            db = SessionLocal()
            
            query = db.query(UserMemory).filter(
                UserMemory.user_id == user_id,
                UserMemory.memory_type == memory_type,
            )
            
            if key:
                query = query.filter(UserMemory.key == key)
            
            results = query.all()
            db.close()
            
            if key and results:
                value = results[0].value
                return json.loads(value) if value.startswith('[') or value.startswith('{') else value
            
            return [json.loads(r.value) for r in results] if results else []
        except Exception as e:
            logger.error(f"Error retrieving memory: {e}")
            return None
    
    def list_user_memories(self, user_id: int, memory_type: Optional[str] = None) -> List[Dict]:
        """List all memories for a user"""
        try:
            db = SessionLocal()
            
            query = db.query(UserMemory).filter(UserMemory.user_id == user_id)
            if memory_type:
                query = query.filter(UserMemory.memory_type == memory_type)
            
            results = query.all()
            db.close()
            
            return [
                {
                    "id": r.id,
                    "type": r.memory_type,
                    "key": r.key,
                    "access_count": r.access_count,
                    "created": r.created_at.isoformat(),
                }
                for r in results
            ]
        except Exception as e:
            logger.error(f"Error listing memories: {e}")
            return []
    
    # ============= Short-term Memory Methods =============
    
    def store_conversation(
        self,
        user_id: int,
        conversation_id: str,
        role: str,
        content: str,
        is_important: bool = False,
    ) -> bool:
        """Store conversation message"""
        try:
            db = SessionLocal()
            
            msg = ConversationMemory(
                user_id=user_id,
                conversation_id=conversation_id,
                role=role,
                content=content,
                is_important=int(is_important),
            )
            db.add(msg)
            db.commit()
            db.close()
            
            # Cache conversation in Redis
            self.cache.add_to_history(user_id, {
                "type": "message",
                "role": role,
                "content": content,
                "timestamp": datetime.utcnow().isoformat(),
            })
            
            return True
        except Exception as e:
            logger.error(f"Error storing conversation: {e}")
            return False
    
    def get_conversation_summary(
        self,
        user_id: int,
        conversation_id: str,
        window_size: int = 20,
    ) -> List[Dict]:
        """Get recent conversation with context"""
        try:
            db = SessionLocal()
            
            messages = db.query(ConversationMemory).filter(
                ConversationMemory.user_id == user_id,
                ConversationMemory.conversation_id == conversation_id,
            ).order_by(ConversationMemory.created_at.desc()).limit(window_size).all()
            
            db.close()
            
            return [
                {
                    "role": m.role,
                    "content": m.content,
                    "timestamp": m.created_at.isoformat(),
                }
                for m in reversed(messages)
            ]
        except Exception as e:
            logger.error(f"Error getting conversation: {e}")
            return []
    
    # ============= Tool Memory Methods =============
    
    def record_tool_call(
        self,
        user_id: int,
        tool_name: str,
        parameters: Dict,
        result: Dict,
        success: bool,
        duration_ms: int,
    ) -> bool:
        """Record tool execution for learning"""
        try:
            db = SessionLocal()
            
            call = ToolCallMemory(
                user_id=user_id,
                tool_name=tool_name,
                parameters=parameters,
                result=result,
                success=int(success),
                duration_ms=duration_ms,
            )
            db.add(call)
            db.commit()
            db.close()
            
            return True
        except Exception as e:
            logger.error(f"Error recording tool call: {e}")
            return False
    
    def get_tool_patterns(self, user_id: int, tool_name: str) -> Dict:
        """Analyze patterns in tool usage"""
        try:
            db = SessionLocal()
            
            calls = db.query(ToolCallMemory).filter(
                ToolCallMemory.user_id == user_id,
                ToolCallMemory.tool_name == tool_name,
            ).all()
            
            db.close()
            
            if not calls:
                return {}
            
            total_calls = len(calls)
            successful = sum(1 for c in calls if c.success)
            avg_duration = sum(c.duration_ms for c in calls) / total_calls
            
            return {
                "tool": tool_name,
                "total_calls": total_calls,
                "success_rate": successful / total_calls,
                "avg_duration_ms": avg_duration,
                "last_call": calls[-1].created_at.isoformat(),
            }
        except Exception as e:
            logger.error(f"Error getting tool patterns: {e}")
            return {}
    
    # ============= Utility Methods =============
    
    def forget_old_memories(self, user_id: int, days: int = 30) -> int:
        """Remove memories older than N days"""
        try:
            db = SessionLocal()
            
            cutoff = datetime.utcnow() - timedelta(days=days)
            deleted = db.query(ConversationMemory).filter(
                ConversationMemory.user_id == user_id,
                ConversationMemory.created_at < cutoff,
            ).delete()
            
            db.commit()
            db.close()
            
            logger.info(f"Forgetting {deleted} old memories for user {user_id}")
            return deleted
        except Exception as e:
            logger.error(f"Error forgetting memories: {e}")
            return 0
    
    def get_user_memory_stats(self, user_id: int) -> Dict:
        """Get memory statistics for user"""
        try:
            db = SessionLocal()
            
            long_term = db.query(UserMemory).filter(UserMemory.user_id == user_id).count()
            conversations = db.query(ConversationMemory).filter(
                ConversationMemory.user_id == user_id
            ).count()
            tool_calls = db.query(ToolCallMemory).filter(
                ToolCallMemory.user_id == user_id
            ).count()
            
            db.close()
            
            return {
                "long_term_memories": long_term,
                "conversation_messages": conversations,
                "tool_calls_recorded": tool_calls,
                "total_memory_items": long_term + conversations + tool_calls,
            }
        except Exception as e:
            logger.error(f"Error getting memory stats: {e}")
            return {}


# Global instance
_memory_system: Optional[AdvancedMemorySystem] = None


def get_memory_system() -> AdvancedMemorySystem:
    """Get or create memory system instance"""
    global _memory_system
    if _memory_system is None:
        _memory_system = AdvancedMemorySystem()
    return _memory_system
