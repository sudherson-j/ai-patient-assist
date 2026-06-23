"""Doctor manager for patient-assist.
Provides `DoctorManager` with list/search operations.
"""
from typing import Dict, List, Optional


class DoctorManager:
    def __init__(self):
        from .db import get_conn
        self._conn_getter = get_conn

    def list_doctors(self, specialty: Optional[str] = None, availability: Optional[str] = None) -> List[Dict]:
        """List all doctors, optionally filtered by specialty or availability."""
        conn = self._conn_getter()
        cur = conn.cursor()
        
        query = "SELECT * FROM doctors WHERE 1=1"
        params = []
        
        if specialty:
            query += " AND lower(specialty) LIKE ?"
            params.append(f"%{specialty.lower()}%")
        
        if availability:
            query += " AND availability = ?"
            params.append(availability)
        
        cur.execute(query, params)
        rows = cur.fetchall()
        conn.close()
        return [dict(r) for r in rows]

    def get_doctor(self, name: str) -> Optional[Dict]:
        """Get a specific doctor by name."""
        conn = self._conn_getter()
        cur = conn.cursor()
        cur.execute("SELECT * FROM doctors WHERE lower(name) LIKE ?", (f"%{name.lower()}%",))
        row = cur.fetchone()
        conn.close()
        return dict(row) if row else None

    def search_doctors(self, query: str) -> List[Dict]:
        """Search doctors by name or specialty."""
        conn = self._conn_getter()
        cur = conn.cursor()
        search_term = f"%{query.lower()}%"
        cur.execute(
            "SELECT * FROM doctors WHERE lower(name) LIKE ? OR lower(specialty) LIKE ?",
            (search_term, search_term)
        )
        rows = cur.fetchall()
        conn.close()
        return [dict(r) for r in rows]

    def get_available_doctors(self) -> List[Dict]:
        """Get all available doctors."""
        return self.list_doctors(availability="Available")

    def get_doctors_by_specialty(self, specialty: str) -> List[Dict]:
        """Get doctors by specialty."""
        return self.list_doctors(specialty=specialty)
