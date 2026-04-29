"""
Redis Cache Setup - Advanced caching for Omnix Agent
Memory, tool results, agent state caching
"""

import json
import logging
import redis
from typing import Any, Optional, Dict
from datetime import timedelta
import hashlib
from app.config_advanced import settings

logger = logging.getLogger(__name__)


class RedisCache:
    """Advanced Redis caching system"""
    
    def __init__(self):
        """Initialize Redis connection"""
        try:
            self.redis_client = redis.from_url(
                settings.redis.url,
                decode_responses=True,
                socket_connect_timeout=5,
                socket_keepalive=True,
                health_check_interval=30,
            )
            # Test connection
            self.redis_client.ping()
            logger.info("✅ Connected to Redis")
        except Exception as e:
            logger.warning(f"Redis unavailable; continuing without cache: {e}")
            self.redis_client = None
    
    def set_memory(self, user_id: int, memory_type: str, data: Any, ttl: Optional[int] = None) -> bool:
        """
        Store user memory
        
        Args:
            user_id: User ID
            memory_type: "short_term", "long_term", or "working"
            data: Data to store
            ttl: Time to live in seconds
        """
        try:
            if not self.redis_client:
                return False
            
            key = f"memory:{user_id}:{memory_type}"
            value = json.dumps(data)
            ttl = ttl or settings.redis.ttl
            
            self.redis_client.setex(key, ttl, value)
            return True
        except Exception as e:
            logger.error(f"Error setting memory: {e}")
            return False
    
    def get_memory(self, user_id: int, memory_type: str) -> Optional[Any]:
        """Retrieve user memory"""
        try:
            if not self.redis_client:
                return None
            
            key = f"memory:{user_id}:{memory_type}"
            value = self.redis_client.get(key)
            return json.loads(value) if value else None
        except Exception as e:
            logger.error(f"Error getting memory: {e}")
            return None
    
    def cache_tool_result(self, tool_name: str, params: Dict, result: Any, ttl: Optional[int] = None) -> bool:
        """Cache tool execution result"""
        try:
            if not self.redis_client:
                return False
            
            # Create hash of parameters for key
            param_hash = hashlib.md5(json.dumps(params, sort_keys=True).encode()).hexdigest()
            key = f"tool:{tool_name}:{param_hash}"
            value = json.dumps(result)
            ttl = ttl or settings.redis.ttl
            
            self.redis_client.setex(key, ttl, value)
            return True
        except Exception as e:
            logger.error(f"Error caching tool result: {e}")
            return False
    
    def get_cached_tool_result(self, tool_name: str, params: Dict) -> Optional[Any]:
        """Get cached tool result"""
        try:
            if not self.redis_client:
                return None
            
            param_hash = hashlib.md5(json.dumps(params, sort_keys=True).encode()).hexdigest()
            key = f"tool:{tool_name}:{param_hash}"
            value = self.redis_client.get(key)
            return json.loads(value) if value else None
        except Exception as e:
            logger.error(f"Error getting cached tool: {e}")
            return None
    
    def set_agent_state(self, user_id: int, agent_id: str, state: Dict, ttl: Optional[int] = None) -> bool:
        """Store agent state for user"""
        try:
            if not self.redis_client:
                return False
            
            key = f"agent_state:{user_id}:{agent_id}"
            value = json.dumps(state)
            ttl = ttl or settings.redis.ttl
            
            self.redis_client.setex(key, ttl, value)
            return True
        except Exception as e:
            logger.error(f"Error setting agent state: {e}")
            return False
    
    def get_agent_state(self, user_id: int, agent_id: str) -> Optional[Dict]:
        """Get agent state for user"""
        try:
            if not self.redis_client:
                return None
            
            key = f"agent_state:{user_id}:{agent_id}"
            value = self.redis_client.get(key)
            return json.loads(value) if value else None
        except Exception as e:
            logger.error(f"Error getting agent state: {e}")
            return None
    
    def add_to_history(self, user_id: int, event: Dict, max_items: int = 100) -> bool:
        """Add event to user history list"""
        try:
            if not self.redis_client:
                return False
            
            key = f"history:{user_id}"
            value = json.dumps(event)
            
            # Add to list
            self.redis_client.lpush(key, value)
            # Keep only last N items
            self.redis_client.ltrim(key, 0, max_items - 1)
            # Set expiration
            self.redis_client.expire(key, settings.redis.ttl)
            
            return True
        except Exception as e:
            logger.error(f"Error adding to history: {e}")
            return False
    
    def get_history(self, user_id: int, limit: int = 50) -> list:
        """Get user history"""
        try:
            if not self.redis_client:
                return []
            
            key = f"history:{user_id}"
            items = self.redis_client.lrange(key, 0, limit - 1)
            return [json.loads(item) for item in items]
        except Exception as e:
            logger.error(f"Error getting history: {e}")
            return []
    
    def clear_user_cache(self, user_id: int) -> bool:
        """Clear all cache for a user"""
        try:
            if not self.redis_client:
                return False
            
            # Find all keys for user
            pattern = f"memory:{user_id}:*"
            keys = self.redis_client.keys(pattern)
            
            if keys:
                self.redis_client.delete(*keys)
            
            return True
        except Exception as e:
            logger.error(f"Error clearing user cache: {e}")
            return False
    
    def health_check(self) -> Dict:
        """Check Redis health"""
        try:
            if not self.redis_client:
                return {"status": "disconnected"}
            
            self.redis_client.ping()
            info = self.redis_client.info()
            return {
                "status": "healthy",
                "memory_used_human": info.get("used_memory_human", "N/A"),
                "connected_clients": info.get("connected_clients", 0),
                "total_commands_processed": info.get("total_commands_processed", 0),
            }
        except Exception as e:
            logger.error(f"Redis health check failed: {e}")
            return {"status": "unhealthy", "error": str(e)}


# Global cache instance
_cache_instance: Optional[RedisCache] = None


def get_cache() -> RedisCache:
    """Get or create Redis cache instance"""
    global _cache_instance
    if _cache_instance is None:
        _cache_instance = RedisCache()
    return _cache_instance
