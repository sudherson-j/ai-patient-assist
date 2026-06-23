#!/usr/bin/env python3
"""Clean up database: truncate users/conversations, drop appointment_old table."""
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "db" / "patient_assist.db"

def cleanup_db():
    if not DB_PATH.exists():
        print(f"Database not found at {DB_PATH}")
        return
    
    conn = sqlite3.connect(str(DB_PATH))
    cur = conn.cursor()
    
    try:
        # Truncate users table
        cur.execute("DELETE FROM users")
        print("✅ Truncated users table")
        
        # Truncate conversations table
        cur.execute("DELETE FROM conversations")
        print("✅ Truncated conversations table")
        
        # Truncate appointments table
        cur.execute("DELETE FROM appointments")
        print("✅ Truncated appointments table")
        
        # Drop appointment_old table if it exists
        cur.execute("DROP TABLE IF EXISTS appointments_old")
        print("✅ Dropped appointments_old table (if existed)")
        
        conn.commit()
        print("\n✅ Database cleanup complete!")
        
    except Exception as e:
        conn.rollback()
        print(f"❌ Error: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    cleanup_db()
