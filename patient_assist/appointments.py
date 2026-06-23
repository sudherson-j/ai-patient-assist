"""In-memory appointment manager for patient-assist.
Provides `AppointmentManager` with basic create/list/cancel/reschedule operations.
"""
from typing import Dict, List, Optional
from datetime import datetime


class AppointmentManager:
    def __init__(self):
        from .db import get_conn
        self._conn_getter = get_conn

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------
    def _fmt(self, dt: datetime):
        day  = dt.strftime("%A, %d %B %Y")
        time = dt.strftime("%I:%M %p").lstrip("0")
        return day, time

    # ------------------------------------------------------------------
    # Create
    # ------------------------------------------------------------------
    def create_appointment(
        self,
        patient_name: str,
        datetime_str: str,
        doctor_id: int,
        user_id: int = None,
    ) -> str:
        try:
            dt = datetime.fromisoformat(datetime_str)
        except Exception:
            return "Invalid date/time. Please try again with a valid time, e.g. 'tomorrow at 9am'."

        conn = self._conn_getter()
        cur  = conn.cursor()

        # Get doctor name for messages
        cur.execute("SELECT name FROM doctors WHERE id=?", (doctor_id,))
        doc_row = cur.fetchone()
        doctor_name = doc_row['name'] if doc_row else "Doctor"

        # Check 1: same patient + same doctor + same time (active only)
        cur.execute(
            "SELECT id FROM appointments WHERE lower(patient)=? AND doctor_id=? AND datetime=? AND status='active'",
            (patient_name.lower(), doctor_id, dt.isoformat()),
        )
        if cur.fetchone():
            conn.close()
            day, time = self._fmt(dt)
            return (
                f"⚠️ Duplicate appointment!\n\n"
                f"{patient_name} already has an appointment with {doctor_name} on {day} at {time}.\n"
                f"Would you like to book a different time or doctor?"
            )

        # Check 2: same patient + same time (any doctor, active only)
        cur.execute(
            "SELECT a.id, d.name FROM appointments a JOIN doctors d ON a.doctor_id = d.id WHERE lower(a.patient)=? AND a.datetime=? AND a.status='active'",
            (patient_name.lower(), dt.isoformat()),
        )
        conflict = cur.fetchone()
        if conflict:
            conn.close()
            day, time = self._fmt(dt)
            return (
                f"⚠️ Time conflict!\n\n"
                f"{patient_name} already has an appointment with {conflict['name']} on {day} at {time}.\n"
                f"Please choose a different time slot."
            )

        # Check 3: same doctor + same time (active only)
        cur.execute(
            "SELECT patient FROM appointments WHERE doctor_id=? AND datetime=? AND status='active'",
            (doctor_id, dt.isoformat()),
        )
        conflict = cur.fetchone()
        if conflict:
            conn.close()
            day, time = self._fmt(dt)
            return (
                f"⚠️ Doctor unavailable!\n\n"
                f"{doctor_name} is already booked on {day} at {time}.\n"
                f"Please choose a different time or another available doctor."
            )

        # All checks passed — create appointment
        cur.execute(
            "INSERT INTO appointments (user_id, patient, datetime, doctor_id, status) VALUES (?, ?, ?, ?, 'active')",
            (user_id, patient_name, dt.isoformat(), doctor_id),
        )
        conn.commit()
        appt_id = cur.lastrowid
        conn.close()

        day, time = self._fmt(dt)
        return (
            f"✅ Appointment confirmed!\n\n"
            f"👤 Patient: {patient_name}\n"
            f"🩺 Doctor: {doctor_name}\n"
            f"📅 Date: {day}\n"
            f"🕐 Time: {time}\n"
            f"🔖 Booking ID: #{appt_id}\n\n"
            f"Please arrive 10 minutes early. Bring a valid ID and insurance card."
        )

    # ------------------------------------------------------------------
    # List
    # ------------------------------------------------------------------
    def list_appointments(
        self,
        patient_name: Optional[str] = None,
        user_id: Optional[int] = None,
        status: Optional[str] = "active",
    ) -> List[Dict]:
        conn = self._conn_getter()
        cur  = conn.cursor()

        conditions, params = [], []
        if user_id is not None:
            conditions.append("a.user_id=?")
            params.append(user_id)
        elif patient_name:
            conditions.append("lower(a.patient)=?")
            params.append(patient_name.lower())
        if status:
            conditions.append("a.status=?")
            params.append(status)

        where = ("WHERE " + " AND ".join(conditions)) if conditions else ""
        query = f"SELECT a.id, a.user_id, a.patient, a.datetime, a.doctor_id, a.status, a.created_at, d.name as doctor FROM appointments a LEFT JOIN doctors d ON a.doctor_id = d.id {where} ORDER BY a.datetime"
        cur.execute(query, params)
        rows = cur.fetchall()
        conn.close()
        return [dict(r) for r in rows]

    # ------------------------------------------------------------------
    # Cancel (soft-delete: mark status='cancelled')
    # ------------------------------------------------------------------
    def cancel_appointment(self, appt_id: int) -> str:
        conn = self._conn_getter()
        cur  = conn.cursor()
        cur.execute(
            "UPDATE appointments SET status='cancelled' WHERE id=? AND status='active'",
            (appt_id,),
        )
        if cur.rowcount:
            conn.commit()
            conn.close()
            return f"✅ Appointment #{appt_id} has been cancelled."
        conn.close()
        # Check if it exists at all (might be already cancelled / wrong id)
        conn2 = self._conn_getter()
        row = conn2.execute("SELECT status FROM appointments WHERE id=?", (appt_id,)).fetchone()
        conn2.close()
        if row:
            return f"Appointment #{appt_id} is already {row['status']}."
        return f"No appointment found with ID #{appt_id}."

    # ------------------------------------------------------------------
    # Reschedule
    # ------------------------------------------------------------------
    def reschedule_appointment(self, appt_id: int, new_datetime_str: str) -> str:
        conn = self._conn_getter()
        cur  = conn.cursor()
        cur.execute(
            "SELECT a.*, d.name FROM appointments a LEFT JOIN doctors d ON a.doctor_id = d.id WHERE a.id=?",
            (appt_id,),
        )
        row = cur.fetchone()
        if not row:
            conn.close()
            return f"No appointment found with ID #{appt_id}."
        if row["status"] != "active":
            conn.close()
            return f"Appointment #{appt_id} is {row['status']} and cannot be rescheduled."
        try:
            new_dt = datetime.fromisoformat(new_datetime_str)
        except Exception:
            conn.close()
            return "Invalid datetime format."

        # Conflict: another active appointment for this doctor at the new time
        cur.execute(
            "SELECT * FROM appointments WHERE id<>? AND doctor_id=? AND datetime=? AND status='active'",
            (appt_id, row["doctor_id"], new_dt.isoformat()),
        )
        if cur.fetchone():
            conn.close()
            day, time = self._fmt(new_dt)
            return f"⚠️ {row['name']} is already booked on {day} at {time}. Please choose a different time."

        cur.execute("UPDATE appointments SET datetime=? WHERE id=?", (new_dt.isoformat(), appt_id))
        conn.commit()
        conn.close()
        day, time = self._fmt(new_dt)
        return (
            f"✅ Appointment rescheduled!\n\n"
            f"👤 Patient: {row['patient']}\n"
            f"🩺 Doctor: {row['name']}\n"
            f"📅 New Date: {day}\n"
            f"🕐 New Time: {time}\n"
            f"🔖 Booking ID: #{appt_id}"
        )

    # ------------------------------------------------------------------
    # Complete
    # ------------------------------------------------------------------
    def complete_appointment(self, appt_id: int) -> str:
        conn = self._conn_getter()
        cur  = conn.cursor()
        cur.execute(
            "UPDATE appointments SET status='completed' WHERE id=? AND status='active'",
            (appt_id,),
        )
        if cur.rowcount:
            conn.commit()
            conn.close()
            return f"✅ Appointment #{appt_id} marked as completed."
        conn.close()
        return f"Appointment #{appt_id} not found or already completed/cancelled."

    # ------------------------------------------------------------------
    # Misc
    # ------------------------------------------------------------------
    def has_appointment(self, patient_name: str) -> bool:
        conn = self._conn_getter()
        cur  = conn.cursor()
        cur.execute(
            "SELECT 1 FROM appointments WHERE lower(patient)=? AND status='active' LIMIT 1",
            (patient_name.lower(),),
        )
        res = cur.fetchone()
        conn.close()
        return bool(res)

        try:
            dt = datetime.fromisoformat(datetime_str)
        except Exception:
            return "Invalid date/time. Please try again with a valid time, e.g. 'tomorrow at 9am'."

        conn = self._conn_getter()
        cur = conn.cursor()

        # Check 1: Patient already has an appointment with the same doctor at the same time
        cur.execute(
            "SELECT id FROM appointments WHERE lower(patient)=? AND lower(doctor)=? AND datetime=?",
            (patient_name.lower(), doctor.lower(), dt.isoformat())
        )
        if cur.fetchone():
            conn.close()
            day = dt.strftime("%A, %d %B %Y")
            time = dt.strftime("%I:%M %p").lstrip("0")
            return (
                f"⚠️ Duplicate appointment!\n\n"
                f"{patient_name} already has an appointment with Dr. {doctor} on {day} at {time}.\n"
                f"Would you like to book a different time or doctor?"
            )

        # Check 2: Patient already has any appointment at that exact time
        cur.execute(
            "SELECT doctor FROM appointments WHERE lower(patient)=? AND datetime=?",
            (patient_name.lower(), dt.isoformat())
        )
        conflict = cur.fetchone()
        if conflict:
            conn.close()
            day = dt.strftime("%A, %d %B %Y")
            time = dt.strftime("%I:%M %p").lstrip("0")
            return (
                f"⚠️ Time conflict!\n\n"
                f"{patient_name} already has an appointment with Dr. {conflict['doctor']} on {day} at {time}.\n"
                f"Please choose a different time slot."
            )

        # Check 3: Doctor is already booked at that time
        cur.execute(
            "SELECT patient FROM appointments WHERE lower(doctor)=? AND datetime=?",
            (doctor.lower(), dt.isoformat())
        )
        conflict = cur.fetchone()
        if conflict:
            conn.close()
            day = dt.strftime("%A, %d %B %Y")
            time = dt.strftime("%I:%M %p").lstrip("0")
            return (
                f"⚠️ Doctor unavailable!\n\n"
                f"Dr. {doctor} is already booked on {day} at {time}.\n"
                f"Please choose a different time or another available doctor."
            )

        # All checks passed — create appointment
        cur.execute("INSERT INTO appointments (patient, datetime, doctor) VALUES (?, ?, ?)", (patient_name, dt.isoformat(), doctor))
        conn.commit()
        appt_id = cur.lastrowid
        conn.close()

        day = dt.strftime("%A, %d %B %Y")
        time = dt.strftime("%I:%M %p").lstrip("0")
        return (
            f"✅ Appointment confirmed!\n\n"
            f"👤 Patient: {patient_name}\n"
            f"🩺 Doctor: Dr. {doctor}\n"
            f"📅 Date: {day}\n"
            f"🕐 Time: {time}\n"
            f"🔖 Booking ID: #{appt_id}\n\n"
            f"Please arrive 10 minutes early. Bring a valid ID and insurance card."
        )
