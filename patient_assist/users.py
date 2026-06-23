"""User manager for patient-assist authentication.
Provides `UserManager` with signup/login/user operations.
"""
from typing import Dict, Optional
import hashlib


class UserManager:
    def __init__(self):
        from .db import get_conn
        self._conn_getter = get_conn

    def _hash_password(self, password: str) -> str:
        """Hash password using SHA256."""
        return hashlib.sha256(password.encode()).hexdigest()

    def signup(self, full_name: str, mobile_number: str, email: str, date_of_birth: str, password: str) -> Dict:
        """Create a new user account."""
        conn = self._conn_getter()
        cur = conn.cursor()
        
        # Check if user exists
        cur.execute("SELECT id FROM users WHERE mobile_number = ? OR email = ?", (mobile_number, email))
        if cur.fetchone():
            conn.close()
            return {"success": False, "message": "User with this mobile or email already exists"}
        
        try:
            password_hash = self._hash_password(password)
            cur.execute(
                """INSERT INTO users (full_name, mobile_number, email, password_hash, date_of_birth) 
                   VALUES (?, ?, ?, ?, ?)""",
                (full_name, mobile_number, email, password_hash, date_of_birth)
            )
            conn.commit()
            user_id = cur.lastrowid
            conn.close()
            return {
                "success": True,
                "message": "Account created successfully",
                "user_id": user_id,
                "full_name": full_name
            }
        except Exception as e:
            conn.close()
            return {"success": False, "message": f"Signup failed: {str(e)}"}

    def login(self, mobile_number: str, password: str) -> Dict:
        """Authenticate user login."""
        conn = self._conn_getter()
        cur = conn.cursor()
        
        password_hash = self._hash_password(password)
        cur.execute(
            "SELECT id, full_name, email FROM users WHERE mobile_number = ? AND password_hash = ?",
            (mobile_number, password_hash)
        )
        user = cur.fetchone()
        conn.close()
        
        if user:
            return {
                "success": True,
                "message": "Login successful",
                "user_id": user['id'],
                "full_name": user['full_name'],
                "email": user['email'],
                "mobile_number": mobile_number
            }
        else:
            return {"success": False, "message": "Invalid mobile number or password"}

    def get_user(self, mobile_number: str) -> Optional[Dict]:
        """Get user by mobile number."""
        conn = self._conn_getter()
        cur = conn.cursor()
        cur.execute("SELECT * FROM users WHERE mobile_number = ?", (mobile_number,))
        user = cur.fetchone()
        conn.close()
        return dict(user) if user else None

    def get_user_by_id(self, user_id: int) -> Optional[Dict]:
        """Get user by ID."""
        conn = self._conn_getter()
        cur = conn.cursor()
        cur.execute("SELECT * FROM users WHERE id = ?", (user_id,))
        user = cur.fetchone()
        conn.close()
        return dict(user) if user else None

    def list_all_users(self) -> list:
        """List all users (for admin/debugging)."""
        conn = self._conn_getter()
        cur = conn.cursor()
        cur.execute("SELECT id, full_name, mobile_number, email, created_at FROM users")
        users = cur.fetchall()
        conn.close()
        return [dict(u) for u in users]
