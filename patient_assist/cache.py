"""Redis cache for conversation storage and retrieval.
Provides high-speed caching layer with fallback to database.
"""
import json
import redis
from typing import Dict, List, Optional
from datetime import datetime, timedelta


class RedisCache:
    def __init__(self, host: str = 'localhost', port: int = 6379, db: int = 0, password: str = None):
        """Initialize Redis connection."""
        try:
            self.redis_client = redis.Redis(
                host=host,
                port=port,
                db=db,
                password=password,
                decode_responses=True,
                socket_connect_timeout=5,
                socket_keepalive=True
            )
            # Test connection
            self.redis_client.ping()
            self.connected = True
            print("✓ Redis cache connected")
        except Exception as e:
            print(f"⚠️  Redis connection failed: {e}. Using database fallback.")
            self.redis_client = None
            self.connected = False

    def is_available(self) -> bool:
        """Check if Redis is available."""
        if not self.connected:
            return False
        try:
            self.redis_client.ping()
            return True
        except:
            self.connected = False
            return False

    # ========== Conversation Storage ==========
    
    def cache_message(self, user_id: int, message: Dict, ttl_hours: int = 24) -> bool:
        """Cache a single message with TTL.
        
        Args:
            user_id: User ID
            message: Message dict with id, text, sender_type, timestamp
            ttl_hours: Time-to-live in hours
        
        Returns:
            True if cached successfully
        """
        if not self.is_available():
            return False
        
        try:
            key = f"message:{user_id}:{message['id']}"
            ttl_seconds = ttl_hours * 3600
            self.redis_client.setex(
                key,
                ttl_seconds,
                json.dumps(message, default=str)
            )
            # Also add to user's message list
            list_key = f"messages:{user_id}"
            self.redis_client.lpush(list_key, message['id'])
            self.redis_client.expire(list_key, ttl_seconds)
            return True
        except Exception as e:
            print(f"Cache write error: {e}")
            return False

    def get_cached_messages(self, user_id: int, limit: int = 100) -> List[Dict]:
        """Get cached messages for a user.
        
        Args:
            user_id: User ID
            limit: Max messages to return
        
        Returns:
            List of cached messages or empty list
        """
        if not self.is_available():
            return []
        
        try:
            list_key = f"messages:{user_id}"
            message_ids = self.redis_client.lrange(list_key, 0, limit - 1)
            
            messages = []
            for msg_id in message_ids:
                key = f"message:{user_id}:{msg_id}"
                cached = self.redis_client.get(key)
                if cached:
                    messages.append(json.loads(cached))
            
            return sorted(messages, key=lambda x: x.get('timestamp', ''))
        except Exception as e:
            print(f"Cache read error: {e}")
            return []

    def clear_user_cache(self, user_id: int) -> bool:
        """Clear all cached messages for a user.
        
        Args:
            user_id: User ID
        
        Returns:
            True if cleared successfully
        """
        if not self.is_available():
            return False
        
        try:
            list_key = f"messages:{user_id}"
            message_ids = self.redis_client.lrange(list_key, 0, -1)
            
            # Delete individual messages
            for msg_id in message_ids:
                key = f"message:{user_id}:{msg_id}"
                self.redis_client.delete(key)
            
            # Delete message list
            self.redis_client.delete(list_key)
            return True
        except Exception as e:
            print(f"Cache clear error: {e}")
            return False

    def cache_conversation_history(self, user_id: int, messages: List[Dict], ttl_hours: int = 24) -> bool:
        """Cache entire conversation history as JSON.
        
        Args:
            user_id: User ID
            messages: List of messages
            ttl_hours: Time-to-live in hours
        
        Returns:
            True if cached successfully
        """
        if not self.is_available():
            return False
        
        try:
            key = f"history:{user_id}"
            ttl_seconds = ttl_hours * 3600
            self.redis_client.setex(
                key,
                ttl_seconds,
                json.dumps(messages, default=str)
            )
            return True
        except Exception as e:
            print(f"History cache error: {e}")
            return False

    def get_cached_history(self, user_id: int) -> Optional[List[Dict]]:
        """Get cached conversation history.
        
        Args:
            user_id: User ID
        
        Returns:
            List of messages or None if not cached
        """
        if not self.is_available():
            return None
        
        try:
            key = f"history:{user_id}"
            cached = self.redis_client.get(key)
            if cached:
                return json.loads(cached)
            return None
        except Exception as e:
            print(f"History cache read error: {e}")
            return None

    # ========== User Session Cache ==========

    def cache_user_session(self, user_id: int, user_data: Dict, ttl_hours: int = 24) -> bool:
        """Cache user session data.
        
        Args:
            user_id: User ID
            user_data: User info dict
            ttl_hours: Time-to-live in hours
        
        Returns:
            True if cached successfully
        """
        if not self.is_available():
            return False
        
        try:
            key = f"user:{user_id}"
            ttl_seconds = ttl_hours * 3600
            self.redis_client.setex(
                key,
                ttl_seconds,
                json.dumps(user_data, default=str)
            )
            return True
        except Exception as e:
            print(f"Session cache error: {e}")
            return False

    def get_cached_user(self, user_id: int) -> Optional[Dict]:
        """Get cached user data.
        
        Args:
            user_id: User ID
        
        Returns:
            User data dict or None
        """
        if not self.is_available():
            return None
        
        try:
            key = f"user:{user_id}"
            cached = self.redis_client.get(key)
            if cached:
                return json.loads(cached)
            return None
        except Exception as e:
            print(f"User cache read error: {e}")
            return None

    # ========== Search Index Cache ==========

    def cache_search_results(self, user_id: int, query: str, results: List[Dict], ttl_hours: int = 6) -> bool:
        """Cache search results.
        
        Args:
            user_id: User ID
            query: Search query
            results: Search results
            ttl_hours: Time-to-live in hours
        
        Returns:
            True if cached successfully
        """
        if not self.is_available():
            return False
        
        try:
            key = f"search:{user_id}:{query}"
            ttl_seconds = ttl_hours * 3600
            self.redis_client.setex(
                key,
                ttl_seconds,
                json.dumps(results, default=str)
            )
            return True
        except Exception as e:
            print(f"Search cache error: {e}")
            return False

    def get_cached_search(self, user_id: int, query: str) -> Optional[List[Dict]]:
        """Get cached search results.
        
        Args:
            user_id: User ID
            query: Search query
        
        Returns:
            Search results or None if not cached
        """
        if not self.is_available():
            return None
        
        try:
            key = f"search:{user_id}:{query}"
            cached = self.redis_client.get(key)
            if cached:
                return json.loads(cached)
            return None
        except Exception as e:
            print(f"Search cache read error: {e}")
            return None

    # ========== Statistics & Monitoring ==========

    def get_cache_stats(self) -> Dict:
        """Get Redis cache statistics.
        
        Returns:
            Dictionary with cache stats
        """
        if not self.is_available():
            return {"status": "offline"}
        
        try:
            info = self.redis_client.info()
            return {
                "status": "online",
                "connected_clients": info.get('connected_clients', 0),
                "used_memory_human": info.get('used_memory_human', 'N/A'),
                "total_commands_processed": info.get('total_commands_processed', 0),
                "keyspace": self.redis_client.info('keyspace')
            }
        except Exception as e:
            return {"status": "error", "error": str(e)}

    def get_user_cache_size(self, user_id: int) -> int:
        """Get number of cached messages for a user.
        
        Args:
            user_id: User ID
        
        Returns:
            Number of cached messages
        """
        if not self.is_available():
            return 0
        
        try:
            list_key = f"messages:{user_id}"
            return self.redis_client.llen(list_key)
        except Exception as e:
            print(f"Cache size error: {e}")
            return 0

    def flush_all(self) -> bool:
        """Flush all Redis cache (DANGEROUS - use with caution)."""
        if not self.is_available():
            return False
        
        try:
            self.redis_client.flushdb()
            return True
        except Exception as e:
            print(f"Cache flush error: {e}")
            return False


# Global cache instance
_redis_cache = None

def get_redis_cache() -> RedisCache:
    """Get or create Redis cache instance."""
    global _redis_cache
    if _redis_cache is None:
        _redis_cache = RedisCache()
    return _redis_cache
