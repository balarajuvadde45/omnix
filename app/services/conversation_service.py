"""
Conversation Service - Conversation management
"""

import logging
from typing import List, Optional
from sqlalchemy.orm import Session
from app.models.conversation import Conversation
from app.models.message import Message

logger = logging.getLogger(__name__)


class ConversationService:
    """Handle conversation operations"""
    
    @staticmethod
    def create_conversation(
        db: Session,
        user_id: int,
        title: str
    ) -> Conversation:
        """Create new conversation"""
        try:
            conversation = Conversation(user_id=user_id, title=title)
            db.add(conversation)
            db.commit()
            db.refresh(conversation)
            
            logger.info(f"Conversation created: {conversation.id}")
            return conversation
        except Exception as e:
            db.rollback()
            logger.error(f"Error creating conversation: {e}")
            raise
    
    @staticmethod
    def get_conversation(db: Session, conversation_id: int) -> Optional[Conversation]:
        """Get conversation by ID"""
        try:
            return db.query(Conversation).filter(
                Conversation.id == conversation_id
            ).first()
        except Exception as e:
            logger.error(f"Error getting conversation: {e}")
            raise
    
    @staticmethod
    def get_user_conversations(db: Session, user_id: int) -> List[Conversation]:
        """Get all conversations for user"""
        try:
            return db.query(Conversation).filter(
                Conversation.user_id == user_id
            ).all()
        except Exception as e:
            logger.error(f"Error getting conversations: {e}")
            raise
    
    @staticmethod
    def add_message(
        db: Session,
        conversation_id: int,
        role: str,
        content: str
    ) -> Message:
        """Add message to conversation"""
        try:
            message = Message(
                conversation_id=conversation_id,
                role=role,
                content=content
            )
            db.add(message)
            db.commit()
            db.refresh(message)
            
            logger.info(f"Message added: {message.id}")
            return message
        except Exception as e:
            db.rollback()
            logger.error(f"Error adding message: {e}")
            raise
