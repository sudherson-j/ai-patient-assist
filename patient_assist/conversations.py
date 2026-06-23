"""Conversation manager for long-term message storage.
Provides `ConversationManager` for saving and retrieving chat history with Redis caching.
"""
from typing import Dict, List, Optional
from datetime import datetime


class ConversationManager:
    def __init__(self, use_cache: bool = True):
        from .db import get_conn
        from .cache import get_redis_cache
        
        self._conn_getter = get_conn
        self.cache = get_redis_cache() if use_cache else None
        self.use_cache = use_cache and self.cache and self.cache.is_available()

    def save_message(self, user_id: int, message_text: str, sender_type: str) -> Dict:
        """Save a message to the database and cache.
        
        Args:
            user_id: ID of the user
            message_text: The message content
            sender_type: 'user' or 'bot'
        
        Returns:
            Dictionary with success status and message ID
        """
        try:
            conn = self._conn_getter()
            cur = conn.cursor()
            cur.execute(
                """INSERT INTO conversations (user_id, message_text, sender_type) 
                   VALUES (?, ?, ?)""",
                (user_id, message_text, sender_type)
            )
            conn.commit()
            message_id = cur.lastrowid
            created_at = datetime.now().isoformat()
            conn.close()
            
            # Cache the message
            if self.use_cache:
                message_obj = {
                    "id": message_id,
                    "message_text": message_text,
                    "sender_type": sender_type,
                    "created_at": created_at
                }
                self.cache.cache_message(user_id, message_obj)
                # Invalidate cached history so next fetch is fresh
                self.cache.redis_client.delete(f"history:{user_id}")
            
            return {
                "success": True,
                "message_id": message_id,
                "timestamp": created_at,
                "cached": self.use_cache
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    def get_conversation_history(self, user_id: int, limit: int = 100) -> List[Dict]:
        """Get conversation history for a user (with Redis caching).
        
        Args:
            user_id: ID of the user
            limit: Maximum number of messages to retrieve
        
        Returns:
            List of messages with timestamps
        """
        # Try cache first
        if self.use_cache:
            cached_messages = self.cache.get_cached_history(user_id)
            if cached_messages:
                return cached_messages[:limit]
        
        # Fall back to database
        conn = self._conn_getter()
        cur = conn.cursor()
        cur.execute(
            """SELECT id, message_text, sender_type, created_at FROM conversations 
               WHERE user_id = ? 
               ORDER BY created_at ASC 
               LIMIT ?""",
            (user_id, limit)
        )
        messages = cur.fetchall()
        conn.close()
        
        result = [dict(m) for m in messages]
        
        # Cache for next time
        if self.use_cache and result:
            self.cache.cache_conversation_history(user_id, result)
        
        return result

    def delete_conversation(self, user_id: int) -> Dict:
        """Delete all messages for a user.
        
        Args:
            user_id: ID of the user
        
        Returns:
            Dictionary with success status and count of deleted messages
        """
        conn = self._conn_getter()
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) as count FROM conversations WHERE user_id = ?", (user_id,))
        count = cur.fetchone()['count']
        
        cur.execute("DELETE FROM conversations WHERE user_id = ?", (user_id,))
        conn.commit()
        conn.close()
        
        # Clear cache
        if self.use_cache:
            self.cache.clear_user_cache(user_id)
        
        return {"success": True, "deleted_count": count}

    def get_user_conversation_stats(self, user_id: int) -> Dict:
        """Get statistics about a user's conversations.
        
        Args:
            user_id: ID of the user
        
        Returns:
            Dictionary with conversation statistics
        """
        conn = self._conn_getter()
        cur = conn.cursor()
        
        cur.execute(
            "SELECT COUNT(*) as total FROM conversations WHERE user_id = ?",
            (user_id,)
        )
        total = cur.fetchone()['total']
        
        cur.execute(
            "SELECT COUNT(*) as user_msgs FROM conversations WHERE user_id = ? AND sender_type = 'user'",
            (user_id,)
        )
        user_msgs = cur.fetchone()['user_msgs']
        
        cur.execute(
            "SELECT COUNT(*) as bot_msgs FROM conversations WHERE user_id = ? AND sender_type = 'bot'",
            (user_id,)
        )
        bot_msgs = cur.fetchone()['bot_msgs']
        
        cur.execute(
            "SELECT MAX(created_at) as last_msg FROM conversations WHERE user_id = ?",
            (user_id,)
        )
        last_msg = cur.fetchone()['last_msg']
        
        conn.close()
        
        cache_size = 0
        if self.use_cache:
            cache_size = self.cache.get_user_cache_size(user_id)
        
        return {
            "total_messages": total,
            "user_messages": user_msgs,
            "bot_messages": bot_msgs,
            "last_message": last_msg,
            "cache_size": cache_size,
            "cached": self.use_cache
        }

    def search_conversations(self, user_id: int, search_term: str) -> List[Dict]:
        """Search user's conversation history (with caching).
        
        Args:
            user_id: ID of the user
            search_term: Text to search for
        
        Returns:
            List of matching messages
        """
        # Try cache first
        if self.use_cache:
            cached_results = self.cache.get_cached_search(user_id, search_term)
            if cached_results:
                return cached_results
        
        # Fall back to database
        conn = self._conn_getter()
        cur = conn.cursor()
        search = f"%{search_term}%"
        cur.execute(
            """SELECT id, message_text, sender_type, created_at FROM conversations 
               WHERE user_id = ? AND message_text LIKE ? 
               ORDER BY created_at DESC""",
            (user_id, search)
        )
        messages = cur.fetchall()
        conn.close()
        
        result = [dict(m) for m in messages]
        
        # Cache results
        if self.use_cache and result:
            self.cache.cache_search_results(user_id, search_term, result)
        
        return result
