"""
User Service - User operations
"""

import logging
from typing import Optional, Dict, Any
from sqlalchemy.orm import Session
from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate

logger = logging.getLogger(__name__)


class UserService:
    """Handle user operations"""
    
    @staticmethod
    def create_user(db: Session, user_data: UserCreate) -> User:
        """Create new user"""
        try:
            # Check if user exists
            existing = db.query(User).filter(User.email == user_data.email).first()
            if existing:
                raise ValueError("User already exists")
            
            # Create user
            user = User(**user_data.dict())
            db.add(user)
            db.commit()
            db.refresh(user)
            
            logger.info(f"User created: {user.id}")
            return user
        except Exception as e:
            db.rollback()
            logger.error(f"Error creating user: {e}")
            raise
    
    @staticmethod
    def get_user(db: Session, user_id: int) -> Optional[User]:
        """Get user by ID"""
        try:
            return db.query(User).filter(User.id == user_id).first()
        except Exception as e:
            logger.error(f"Error getting user: {e}")
            raise
    
    @staticmethod
    def update_user(db: Session, user_id: int, user_data: UserUpdate) -> Optional[User]:
        """Update user"""
        try:
            user = db.query(User).filter(User.id == user_id).first()
            if not user:
                return None
            
            for key, value in user_data.dict(exclude_unset=True).items():
                setattr(user, key, value)
            
            db.commit()
            db.refresh(user)
            
            logger.info(f"User updated: {user_id}")
            return user
        except Exception as e:
            db.rollback()
            logger.error(f"Error updating user: {e}")
            raise
    
    @staticmethod
    def delete_user(db: Session, user_id: int) -> bool:
        """Delete user"""
        try:
            user = db.query(User).filter(User.id == user_id).first()
            if not user:
                return False
            
            db.delete(user)
            db.commit()
            
            logger.info(f"User deleted: {user_id}")
            return True
        except Exception as e:
            db.rollback()
            logger.error(f"Error deleting user: {e}")
            raise
