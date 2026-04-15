"""
Omnix Agent - Universal AI Assistant
Main package initialization
"""

__version__ = "1.0.0"
__author__ = "Omnix Team"
__description__ = "Universal AI Assistant capable of handling any user request"

# Import configuration
from app.config import settings

# Import database
from app.database import Base, SessionLocal, get_db, init_db

# Import all models to ensure they're registered with Base
from app.models import (
    User,
    Conversation,
    Message,
    Booking,
    APIKey,
    ServiceProvider,
    AuditLog
)

# Import tools
from app.tools import AVAILABLE_TOOLS, get_tool, list_tools

# Import services
from app.services import UserService, ConversationService, BookingService

# Import agent
from app.agents import OmnixAgent, get_omnix_agent

__all__ = [
    # Version info
    "__version__",
    "__author__",
    "__description__",
    
    # Core
    "settings",
    "Base",
    "SessionLocal",
    "get_db",
    "init_db",
    
    # Models
    "User",
    "Conversation",
    "Message",
    "Booking",
    "APIKey",
    "ServiceProvider",
    "AuditLog",
    
    # Services
    "UserService",
    "ConversationService",
    "BookingService",
    
    # Tools
    "AVAILABLE_TOOLS",
    "get_tool",
    "list_tools",
    
    # Agent
    "OmnixAgent",
    "get_omnix_agent",
]

