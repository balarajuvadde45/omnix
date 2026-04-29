"""
Cache Management for Omnix Agent

Handles local cache storage for:
- User context with context_id
- Conversation history
- User preferences and learned behaviors
- Interaction history

No database needed - uses local JSON files organized by context_id
"""

import json
import os
from datetime import datetime
from typing import Dict, Any, Optional, List
import uuid
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

CACHE_DIR = Path("cache")
CACHE_DIR.mkdir(exist_ok=True)


class ContextCache:
    """Manages context storage using local cache files"""
    
    @staticmethod
    def create_context_id() -> str:
        """Generate a unique context ID"""
        return str(uuid.uuid4())[:8]
    
    @staticmethod
    def _get_context_file(context_id: str) -> Path:
        """Get file path for a context"""
        return CACHE_DIR / f"{context_id}.json"
    
    @staticmethod
    def save_context(context_id: str, data: Dict[str, Any]) -> bool:
        """Save context data to cache file"""
        try:
            file_path = ContextCache._get_context_file(context_id)
            
            # Add metadata
            data["_metadata"] = {
                "context_id": context_id,
                "created": datetime.utcnow().isoformat(),
                "last_updated": datetime.utcnow().isoformat(),
            }
            
            with open(file_path, 'w') as f:
                json.dump(data, f, indent=2)
            
            logger.info(f"✅ Context saved: {context_id}")
            return True
        except Exception as e:
            logger.error(f"❌ Failed to save context {context_id}: {e}")
            return False
    
    @staticmethod
    def load_context(context_id: str) -> Optional[Dict[str, Any]]:
        """Load context data from cache file"""
        try:
            file_path = ContextCache._get_context_file(context_id)
            
            if not file_path.exists():
                logger.warning(f"⚠️ Context not found: {context_id}")
                return None
            
            with open(file_path, 'r') as f:
                data = json.load(f)
            
            logger.info(f"✅ Context loaded: {context_id}")
            return data
        except Exception as e:
            logger.error(f"❌ Failed to load context {context_id}: {e}")
            return None
    
    @staticmethod
    def update_context(context_id: str, updates: Dict[str, Any]) -> bool:
        """Update existing context with new data"""
        try:
            # Load existing context
            data = ContextCache.load_context(context_id)
            if data is None:
                data = {}
            
            # Update with new data
            data.update(updates)
            
            # Update the last_modified timestamp
            if "_metadata" not in data:
                data["_metadata"] = {}
            data["_metadata"]["last_updated"] = datetime.utcnow().isoformat()
            
            # Save back
            return ContextCache.save_context(context_id, data)
        except Exception as e:
            logger.error(f"❌ Failed to update context {context_id}: {e}")
            return False
    
    @staticmethod
    def delete_context(context_id: str) -> bool:
        """Delete a context file"""
        try:
            file_path = ContextCache._get_context_file(context_id)
            if file_path.exists():
                file_path.unlink()
                logger.info(f"✅ Context deleted: {context_id}")
                return True
            return False
        except Exception as e:
            logger.error(f"❌ Failed to delete context {context_id}: {e}")
            return False
    
    @staticmethod
    def list_contexts() -> List[str]:
        """List all available contexts"""
        try:
            contexts = []
            for file_path in CACHE_DIR.glob("*.json"):
                contexts.append(file_path.stem)
            logger.info(f"📋 Found {len(contexts)} cached contexts")
            return contexts
        except Exception as e:
            logger.error(f"❌ Failed to list contexts: {e}")
            return []


class UserCache:
    """Manages user-specific cache (preferences, history, learned behaviors)"""
    
    @staticmethod
    def get_user_profile(user_id: int, context_id: str) -> Dict[str, Any]:
        """Get or create user profile"""
        user_profile = {
            "user_id": user_id,
            "context_id": context_id,
            "preferences": {},
            "conversation_history": [],
            "learned_behaviors": {
                "favorite_services": [],
                "common_locations": [],
                "service_interests": [],
            },
            "interaction_count": 0
        }
        
        # Try to load from cache
        cached = ContextCache.load_context(context_id)
        if cached and cached.get("user_id") == user_id:
            user_profile.update(cached)
            logger.info(f"📦 Loaded user profile for {user_id} from cache")
        
        return user_profile
    
    @staticmethod
    def save_user_profile(profile: Dict[str, Any]) -> bool:
        """Save user profile to cache"""
        return ContextCache.save_context(profile["context_id"], profile)
    
    @staticmethod
    def add_to_history(context_id: str, role: str, content: str) -> bool:
        """Add message to conversation history"""
        try:
            context = ContextCache.load_context(context_id)
            if context is None:
                logger.warning(f"⚠️ Context not found: {context_id}")
                return False
            
            if "conversation_history" not in context:
                context["conversation_history"] = []
            
            context["conversation_history"].append({
                "role": role,
                "content": content,
                "timestamp": datetime.utcnow().isoformat()
            })
            
            return ContextCache.save_context(context_id, context)
        except Exception as e:
            logger.error(f"❌ Failed to add to history: {e}")
            return False
    
    @staticmethod
    def update_learned_behaviors(context_id: str, service_name: str) -> bool:
        """Track user's interest in a service"""
        try:
            context = ContextCache.load_context(context_id)
            if context is None:
                return False
            
            if "learned_behaviors" not in context:
                context["learned_behaviors"] = {}
            if "service_interests" not in context["learned_behaviors"]:
                context["learned_behaviors"]["service_interests"] = []
            
            services = context["learned_behaviors"]["service_interests"]
            
            # Find or add service interest
            service_found = False
            for svc in services:
                if svc["name"] == service_name:
                    svc["count"] = svc.get("count", 0) + 1
                    svc["last_accessed"] = datetime.utcnow().isoformat()
                    service_found = True
                    break
            
            if not service_found:
                services.append({
                    "name": service_name,
                    "count": 1,
                    "first_accessed": datetime.utcnow().isoformat(),
                    "last_accessed": datetime.utcnow().isoformat()
                })
            
            return ContextCache.save_context(context_id, context)
        except Exception as e:
            logger.error(f"❌ Failed to update learned behaviors: {e}")
            return False


class CacheManager:
    """High-level cache management interface"""
    
    @staticmethod
    def initialize_session(user_id: int) -> str:
        """Initialize a new session and return context_id"""
        context_id = ContextCache.create_context_id()
        profile = UserCache.get_user_profile(user_id, context_id)
        UserCache.save_user_profile(profile)
        logger.info(f"🚀 New session initialized: {context_id} for user {user_id}")
        return context_id
    
    @staticmethod
    def restore_session(context_id: str) -> Optional[Dict[str, Any]]:
        """Restore a previous session"""
        return ContextCache.load_context(context_id)
    
    @staticmethod
    def log_interaction(context_id: str, user_request: str, agent_response: str):
        """Log an interaction to cache"""
        UserCache.add_to_history(context_id, "user", user_request)
        UserCache.add_to_history(context_id, "agent", agent_response)
    
    @staticmethod
    def record_service_interest(context_id: str, service_name: str):
        """Record that user is interested in a service"""
        UserCache.update_learned_behaviors(context_id, service_name)


# Quick test
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    # Create a new context
    ctx_id = ContextCache.create_context_id()
    print(f"✅ Created context: {ctx_id}")
    
    # Save data
    data = {
        "user_id": 1,
        "preferences": {"location": "Ongole, AP"},
        "status": "active"
    }
    ContextCache.save_context(ctx_id, data)
    
    # Load data
    loaded = ContextCache.load_context(ctx_id)
    print(f"✅ Loaded: {loaded}")
    
    # List all
    all_ctx = ContextCache.list_contexts()
    print(f"✅ All contexts: {all_ctx}")
