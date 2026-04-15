"""
Booking Service - Booking operations
"""

import logging
from typing import Optional, List
from sqlalchemy.orm import Session
from app.models.booking import Booking

logger = logging.getLogger(__name__)


class BookingService:
    """Handle booking operations"""
    
    @staticmethod
    def create_booking(db: Session, booking_data: dict) -> Booking:
        """Create new booking"""
        try:
            booking = Booking(**booking_data)
            db.add(booking)
            db.commit()
            db.refresh(booking)
            
            logger.info(f"Booking created: {booking.id}")
            return booking
        except Exception as e:
            db.rollback()
            logger.error(f"Error creating booking: {e}")
            raise
    
    @staticmethod
    def get_booking(db: Session, booking_id: int) -> Optional[Booking]:
        """Get booking by ID"""
        try:
            return db.query(Booking).filter(Booking.id == booking_id).first()
        except Exception as e:
            logger.error(f"Error getting booking: {e}")
            raise
    
    @staticmethod
    def get_user_bookings(db: Session, user_id: int) -> List[Booking]:
        """Get all bookings for user"""
        try:
            return db.query(Booking).filter(Booking.user_id == user_id).all()
        except Exception as e:
            logger.error(f"Error getting bookings: {e}")
            raise
    
    @staticmethod
    def update_booking(db: Session, booking_id: int, booking_data: dict) -> Optional[Booking]:
        """Update booking"""
        try:
            booking = db.query(Booking).filter(Booking.id == booking_id).first()
            if not booking:
                return None
            
            for key, value in booking_data.items():
                setattr(booking, key, value)
            
            db.commit()
            db.refresh(booking)
            
            logger.info(f"Booking updated: {booking_id}")
            return booking
        except Exception as e:
            db.rollback()
            logger.error(f"Error updating booking: {e}")
            raise
    
    @staticmethod
    def cancel_booking(db: Session, booking_id: int) -> bool:
        """Cancel booking"""
        try:
            booking = db.query(Booking).filter(Booking.id == booking_id).first()
            if not booking:
                return False
            
            booking.status = "cancelled"
            db.commit()
            
            logger.info(f"Booking cancelled: {booking_id}")
            return True
        except Exception as e:
            db.rollback()
            logger.error(f"Error cancelling booking: {e}")
            raise
