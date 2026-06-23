"""Main router for patient-assist agent.
Simple intent routing based on keywords, delegates to 4 specialized agents.
"""
import os
import re
from datetime import datetime, timedelta
from .knowledge import answer_general, DOCTORS
from .policy import ecg_guidance
from .appointments import AppointmentManager
from .llm import llm_answer
from .intent import detect_intent as detect_intent_llm
from .langgraph_agent import handle as langgraph_handle
from .health_agent import HealthQAAgent
from .lab_agent import LabReportAgent


_appt_mgr = AppointmentManager()
_health_agent = HealthQAAgent()
_lab_agent = LabReportAgent()

# Global variables to store current user context
_current_patient_name = "Patient"
_current_user_id = None


def detect_intent(query: str, history: list = None) -> str:
    return detect_intent_llm(query, history=history)


def _is_appointment_followup(query: str, history: list) -> bool:
    """Check if this is a yes/no/follow-up reply to a previous appointment message."""
    if not history:
        return False
    short_replies = {"yes", "no", "ok", "sure", "nope", "yeah", "nah", "cancel", "confirm"}
    q = query.lower().strip().rstrip(".").rstrip("!")

    # Queries that clearly express a new intent — never treat as follow-up
    new_intent_words = {"check", "list", "show", "what", "how", "tell", "which", "where", "when", "who", "view", "get", "find"}
    first_word = q.split()[0]
    if first_word in new_intent_words:
        return False
    # "cancel" alone = follow-up short reply; "cancel my/the/appointment ..." = new intent
    if first_word == "cancel" and len(q.split()) > 1:
        return False

    # Only consider it a follow-up if it's a very short reply (≤ 4 words) OR an explicit short reply token
    if q not in short_replies and len(query.split()) > 4:
        return False

    # Check if the last bot message was about an appointment
    for msg in reversed(history):
        if msg.get("role") == "bot":
            text = msg.get("text", "").lower()
            if any(w in text for w in ["appointment", "book", "doctor", "duplicate", "conflict", "unavailable", "confirmed", "rescheduled"]):
                return True
            break
    return False


def _parse_datetime(text: str) -> str:
    """Parse natural language date/time into ISO format string."""
    text = text.lower().strip()
    now = datetime.now()

    # "next slot" / "next available" → default to tomorrow 9 AM
    if re.search(r"next\s+(slot|available|opening|time)", text):
        return (now + timedelta(days=1)).replace(hour=9, minute=0, second=0, microsecond=0).isoformat()

    # "tonight" → today at 8 PM (unless a time is also given)
    # "tonight" → today; if no explicit time given default to 8 PM
    if "tonight" in text:
        base = now
        if not re.search(r"\d{1,2}(?::\d{2})?\s*(?:am|pm)", text):
            return base.replace(hour=20, minute=0, second=0, microsecond=0).isoformat()
    # Relative days (elif so "tonight" base is not overwritten)
    elif "today" in text:
        base = now
    elif "tomorrow" in text:
        base = now + timedelta(days=1)
    elif "day after tomorrow" in text:
        base = now + timedelta(days=2)
    else:
        # Try to match weekday names
        weekdays = ["monday","tuesday","wednesday","thursday","friday","saturday","sunday"]
        base = None
        for i, day in enumerate(weekdays):
            if day in text:
                days_ahead = (i - now.weekday()) % 7 or 7
                base = now + timedelta(days=days_ahead)
                break
        if not base:
            # Try explicit date patterns like "23rd june", "june 23", "23/06", "2026-07-01"
            m = re.search(r"(\d{4}-\d{2}-\d{2})", text)
            if m:
                base = datetime.strptime(m.group(1), "%Y-%m-%d")
            else:
                m = re.search(r"(\d{1,2})[\/\-](\d{1,2})", text)
                if m:
                    month, day = int(m.group(1)), int(m.group(2))
                    base = now.replace(month=month, day=day)
                else:
                    base = now + timedelta(days=1)  # default tomorrow

    # Parse time — prefer explicit am/pm first to avoid grabbing IDs like "#16"
    # Handle various formats: "9am", "9 am", "9 a.m", "9 a.m.", "09:30am", etc.
    m = re.search(r"(\d{1,2})(?::(\d{2}))?\s*([ap])\.?m\.?", text, re.I)
    if not m:
        # HH:MM without am/pm
        m = re.search(r"(\d{1,2}):(\d{2})", text)
    if not m:
        # Last resort: isolated 1-12 (word boundary, not preceded by # or /)
        m = re.search(r"(?<![#/])(?<!\d)\b([1-9]|1[0-2])\b(?!\d)", text)
    if m:
        hour = int(m.group(1))
        minute = int(m.group(2)) if m.group(2) else 0
        period = m.group(3).lower()[0] if m.group(3) else None  # Get 'a' or 'p' from group 3
        if period == "p" and hour != 12:
            hour += 12
        elif period == "a" and hour == 12:
            hour = 0
        elif period is None and hour < 7:
            hour += 12  # ambiguous hour < 7 → assume PM
    else:
        hour, minute = 9, 0  # default 9am

    result = base.replace(hour=hour, minute=minute, second=0, microsecond=0)
    return result.isoformat()


def _resolve_doctor(text: str) -> int:
    """Resolve doctor name or specialty to doctor ID from database."""
    from .db import get_conn
    text_lower = text.lower().strip()
    conn = get_conn()
    cur = conn.cursor()

    # Check direct name match (case-insensitive)
    cur.execute("SELECT id FROM doctors WHERE LOWER(name) LIKE ? LIMIT 1", (f"%{text_lower}%",))
    row = cur.fetchone()
    if row:
        conn.close()
        return row["id"]

    # Check by specialty match
    cur.execute(
        "SELECT id FROM doctors WHERE LOWER(specialty) = ? AND availability = 'Available' LIMIT 1",
        (text_lower,),
    )
    row = cur.fetchone()
    if row:
        conn.close()
        return row["id"]

    # Use LLM to map natural language → specialty, then get ID
    try:
        from groq import Groq
        if Groq and os.environ.get("GROQ_API_KEY"):
            cur.execute("SELECT DISTINCT specialty FROM doctors")
            specialties = [r["specialty"] for r in cur.fetchall()]
            client = Groq(api_key=os.environ.get("GROQ_API_KEY"))
            response = client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=[
                    {"role": "system", "content": (
                        f"Map the user's description to the single closest medical specialty from this exact list only: {', '.join(specialties)}. "
                        f"Do NOT invent specialties. Respond with ONLY the exact specialty name from the list."
                    )},
                    {"role": "user", "content": text},
                ],
                max_tokens=15,
                temperature=0,
            )
            llm_specialty = response.choices[0].message.content.strip()
            cur.execute(
                "SELECT id FROM doctors WHERE specialty = ? AND availability = 'Available' LIMIT 1",
                (llm_specialty,),
            )
            row = cur.fetchone()
            if row:
                conn.close()
                return row["id"]
    except Exception:
        pass

    conn.close()
    # Default to first available doctor
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT id FROM doctors WHERE availability = 'Available' LIMIT 1")
    row = cur.fetchone()
    conn.close()
    return row["id"] if row else 1  # fallback to ID 1


def _find_appointment_from_history(history: list) -> dict:
    """Extract appointment details (id, patient, doctor, datetime) from the last confirmation in history."""
    from .db import get_conn
    # Scan history in reverse for a bot confirmation or appointment context
    for msg in reversed(history):
        if msg.get("role") != "bot":
            continue
        text = msg.get("text", "")
        # Look for "Booking ID: #N" in a confirmation message
        m = re.search(r"Booking ID:\s*#(\d+)", text)
        if m:
            appt_id = int(m.group(1))
            conn = get_conn()
            cur = conn.cursor()
            cur.execute("SELECT * FROM appointments WHERE id=?", (appt_id,))
            row = cur.fetchone()
            conn.close()
            if row:
                return dict(row)
    # Fallback: find latest appointment for the patient mentioned in history
    patient = None
    for msg in reversed(history):
        if msg.get("role") == "user":
            m = re.search(r"(?:for|book for)\s+([a-zA-Z]+)", msg.get("text", ""), re.I)
            if m:
                patient = m.group(1).title()
                break
    if patient:
        try:
            conn = get_conn()
            cur = conn.cursor()
            cur.execute("SELECT * FROM appointments WHERE lower(patient)=? ORDER BY id DESC LIMIT 1", (patient.lower(),))
            row = cur.fetchone()
            conn.close()
            if row:
                return dict(row)
        except Exception:
            pass
    return {}


def _parse_reschedule_query(query: str, history: list) -> str:
    """Reschedule an existing appointment using NL: extract new time from query, appointment from history.
    Falls back to creating a new booking if no appointment is found but a time was specified."""
    from .db import get_conn
    # Allow explicit ID in query: 'reschedule appointment 5 to 11am' or 'reschedule #5'
    m = re.search(r"(?:appointment\s+#?|#)(\d+)", query, re.I)
    if m:
        appt_id = int(m.group(1))
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("SELECT * FROM appointments WHERE id=?", (appt_id,))
        row = cur.fetchone()
        conn.close()
        appt = dict(row) if row else {}
    else:
        appt = _find_appointment_from_history(history)

    if not appt:
        # No appointment found - check if user is just giving a time after a failed booking
        # If so, try to create a new booking instead
        q_lower = query.lower()
        has_time = bool(re.search(r"\b\d{1,2}(?::\d{2})?\s*(?:am|pm|a\.m|p\.m)\b", q_lower))
        if has_time and any(w in q_lower for w in ["move", "change", "shift", "different", "try"]):
            # User is trying to provide a new time - create new appointment instead
            return _parse_appointment_query(f"book appointment {query}")
        
        return ("I couldn't find which appointment to reschedule. "
                "Please say the booking ID, e.g. 'reschedule appointment #5 to 11am'.")

    new_dt_str = _parse_datetime(query)
    return _appt_mgr.reschedule_appointment(appt["id"], new_dt_str)


def _parse_appointment_query(query: str) -> str:
    """Parse natural language appointment request and create it."""
    try:
        q = query.lower()

        # Extract patient name — look for patterns like "for ram", "ram's appointment", or first word after create/book
        patient = None
        m = re.search(r"(?:for|book for|create for)\s+([a-z]+)", q)
        if m:
            patient = m.group(1).title()
        else:
            # Try: "book/create/schedule <Name> at/for/with..."
            # Exclude time words from being treated as patient name
            time_words = r"(?:today|tomorrow|monday|tuesday|wednesday|thursday|friday|saturday|sunday|next|at|on|\d)"
            m = re.search(rf"(?:create|book|schedule)\s+([a-z][a-z]*)\s+(?:{time_words})", q)
            if m:
                candidate = m.group(1).strip()
                # Make sure it's not a time word itself
                if candidate not in ["today","tomorrow","next","at","on","for"]:
                    patient = candidate.title()

        # If no patient name extracted, use the logged-in user's name
        if not patient:
            global _current_patient_name
            patient = _current_patient_name or "Patient"

        # Extract doctor/specialty — look for "with <doctor/specialty>"
        doctor_id = None
        m = re.search(r"with\s+(.+?)(?:\s+at|\s+on|\s+for|$)", q)
        if m:
            doctor_id = _resolve_doctor(m.group(1).strip())
        if not doctor_id:
            # Default to General Practitioner
            from .db import get_conn
            conn = get_conn()
            cur = conn.cursor()
            cur.execute("SELECT id FROM doctors WHERE specialty = 'General Practitioner'")
            row = cur.fetchone()
            conn.close()
            doctor_id = row["id"] if row else 1  # fallback to ID 1 if GP not found

        # Extract datetime
        dt_str = _parse_datetime(query)

        result = _appt_mgr.create_appointment(patient, dt_str, doctor_id)
        return result
    
    except Exception as e:
        print(f"Error in _parse_appointment_query: {e}")
        import traceback
        traceback.print_exc()
        return f"I encountered an error booking your appointment: {str(e)[:100]}"


# Regex that reliably signals an explicit booking request regardless of other content
# Matches: "book appointment", "book Ram tomorrow", "book for John", "book me with", "schedule slot", etc.
_BOOKING_RE = re.compile(
    r"\b(book|schedule|create|make|set\s+up|fix)\s+"
    r"(?:an?\s+)?(?:appointment|appt|slot\b"
    r"|(?:for\s+\w+|me\b|[A-Za-z]+\s+(?:today|tomorrow|monday|tuesday|wednesday|thursday|friday|saturday|sunday|at\s|\d)))",
    re.I
)


def handle(query: str, history: list = None, user_id: int = None, patient_name: str = None) -> str:
    """Main handler for patient assist queries with robust error handling.
    
    Args:
        query: User's message
        history: Conversation history
        user_id: Logged-in user ID
        patient_name: Logged-in patient's name
    """
    try:
        history = history or []
        # Store patient_name and user_id in module globals for use in nested functions
        global _current_patient_name, _current_user_id
        _current_patient_name = patient_name or "Patient"
        _current_user_id = user_id

        # Pre-flight: explicit booking phrase in query — handle regardless of intent classifier
        # This catches mixed queries like "I have chest pain, book an appointment and give first aid"
        if _BOOKING_RE.search(query) and not _is_appointment_followup(query, history):
            appt_response = _parse_appointment_query(query)
            # If the query also contains health content, append health advice
            health_re = re.compile(
                r"\b(pain|ache|hurt|symptom|fever|nausea|dizzy|bleed|first aid|cough|breath|swelling|vomit|faint|allerg)\w*\b",
                re.I
            )
            if health_re.search(query):
                # Strip the booking part so LLM only sees the health question
                health_query = _BOOKING_RE.sub("", query)
                health_query = re.sub(r"\b(next slot|next available|also|and)\b", "", health_query, flags=re.I).strip()
                health_response = llm_answer(health_query, history=history)
                return f"{appt_response}\n\n---\n\n{health_response}"
            return appt_response

        # Handle follow-up replies in context of prior appointment messages
        if _is_appointment_followup(query, history):
            q_lower = query.lower().strip().rstrip(".!")
            # Negative response — user does not want to proceed
            if q_lower in {"no", "nope", "nah", "never mind", "cancel it", "dont", "don't"}:
                return "No problem! Your original booking request has been cancelled. Let me know if you'd like to book at a different time or with a different doctor. 😊"
            
            # New booking request (check BEFORE reschedule, since "book at 10am" has time mention)
            if any(w in q_lower for w in ["book", "create", "schedule", "yes"]):
                return _parse_appointment_query(query)
            
            # Reschedule request — explicit keyword OR a time mention ONLY if no booking keyword
            has_reschedule_word = any(w in q_lower for w in ["reschedule", "change", "move", "shift", "different time", "another time"])
            has_time_mention = bool(re.search(r"\b\d{1,2}(?::\d{2})?\s*(?:am|pm|a\.m|p\.m)\b", q_lower))
            if has_reschedule_word or has_time_mention:
                return _parse_reschedule_query(query, history)
            
            # Ambiguous — return a safe deterministic prompt, never let LLM hallucinate an action
            return "Could you clarify? Say 'reschedule to [time]' to move the appointment, or 'no' to cancel the request."

        intent = detect_intent(query, history=history)
        if intent == "appointment":
            if os.environ.get("OPENAI_API_KEY"):
                return langgraph_handle(query)

            q_lower = query.lower()
            if any(w in q_lower for w in ["reschedule", "move", "shift", "change"]):
                return _parse_reschedule_query(query, history)

            if any(w in q_lower for w in ["create", "book", "schedule", "make", "set up", "fix"]):
                return _parse_appointment_query(query)

            if "cancel" in q_lower:
                m = re.search(r"cancel\s+(?:#?(?:appointment\s+)?)?(\d+)", query, re.I)
                if m:
                    return _appt_mgr.cancel_appointment(int(m.group(1)))
                name_m = re.search(r"(?:my|for)\s+([A-Za-z]+)", query, re.I)
                patient = name_m.group(1) if name_m else None
                items = _appt_mgr.list_appointments(patient) if patient else _appt_mgr.list_appointments()
                if not items:
                    return "You have no appointments to cancel."
                lines = [f"• #{i['id']}: {i['patient']} with Dr. {i['doctor']} at {i['datetime']}" for i in items]
                return "Which appointment would you like to cancel? Reply with the ID:\n" + "\n".join(lines)

            if any(w in q_lower for w in ["list", "show", "my appointment", "upcoming"]):
                m = re.search(r"for\s+(?P<name>[A-Za-z ]+)", query, re.I)
                if m:
                    items = _appt_mgr.list_appointments(m.group("name").strip())
                else:
                    items = _appt_mgr.list_appointments()
                if not items:
                    return "No appointments found."
                lines = []
                for i in items:
                    lines.append(f"• #{i['id']}: {i['patient']} with Dr. {i['doctor']} at {i['datetime']}")
                return "Appointments:\n" + "\n".join(lines)

            return "I can help you book, list, or cancel appointments. Example: 'Book Ram tomorrow at 9am with general physician'"

        elif intent == "ecg":
            guidance = ecg_guidance(query)
            if "No specific ECG guidance found" in guidance:
                if os.environ.get("OPENAI_API_KEY"):
                    result = langgraph_handle(query)
                    if not result.startswith("LangGraph unavailable"):
                        return result
                return _health_agent.ask_llm(query)
            return guidance
        elif intent == "lab":
            # Handle lab report uploads and analysis
            if "upload" in query.lower() or "analyze" in query.lower() or "pdf" in query.lower():
                # In a real app, this would get the file path from the request
                return _lab_agent.get_report_history(user_id=1)  # Default user_id; should come from session
            return _lab_agent.get_report_history(user_id=1)
        elif intent == "health":
            return _health_agent.handle(query, user_id=1)
        elif intent == "policy":
            if os.environ.get("OPENAI_API_KEY"):
                return langgraph_handle(query)
            try:
                from .rag import query_documents
                docs = query_documents(query, k=3)
                if docs:
                    return "\n---\n".join(docs)
            except Exception:
                pass
            return llm_answer(query, history=history)
        else:
            # Safety net: intent may have been misclassified
            q_lower = query.lower()
            # Reschedule check — must come first to avoid 'schedule' inside 'reschedule' matching the booking path
            if re.search(r"\breschedule\b", q_lower) or \
               (any(w in q_lower for w in ["move", "shift", "change"]) and "appointment" in q_lower):
                return _parse_reschedule_query(query, history)
            # Booking check — use \b so 'schedule' in 'reschedule' doesn't match
            if re.search(r"\b(book|create|make|fix)\b", q_lower) and \
               any(w in q_lower for w in ["appointment", "appt", "slot"]):
                return _parse_appointment_query(query)
            
            # Route to appropriate agent based on content
            if any(w in q_lower for w in ["symptom", "pain", "ache", "hurt", "fever", "nausea", "dizzy", "bleed", "which doctor"]):
                return _health_agent.handle(query, user_id=1)
            
            if os.environ.get("OPENAI_API_KEY"):
                result = langgraph_handle(query)
                if not result.startswith("LangGraph unavailable"):
                    return result
            return _health_agent.ask_llm(query)
    
    except Exception as e:
        # Catch any regex or processing errors
        import traceback
        print(f"Error in main_agent.handle(): {e}")
        print(traceback.format_exc())
        
        # Return a safe fallback response
        if "no such group" in str(e).lower():
            return "I'm having trouble understanding that. Could you rephrase your request?"
        
        # Try to answer with LLM as fallback
        try:
            return llm_answer(query, history=history)
        except:
            return "I encountered an error processing your request. Please try again."


if __name__ == "__main__":
    print("Patient Assist demo. Type 'exit' to quit.")
    while True:
        q = input("Query> ").strip()
        if q.lower() in ("exit", "quit"):
            break
        print(handle(q))
