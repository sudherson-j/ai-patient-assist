# Patient Assist AI: Comprehensive Learning Guide

## Interview Preparation & End-to-End System Understanding

**Target Audience:** Experienced developers (10+ years) new to Python and AI fundamentals  
**Duration:** Deep dive covering architecture, components, real-world flows, and code execution  
**Interview Prep Focus:** System design, component interactions, code patterns, and problem-solving

---

## 📋 Table of Contents

1. [System Overview & Architecture](#1-system-overview--architecture)
2. [Technology Stack & Why These Choices](#2-technology-stack--why-these-choices)
3. [Core Concepts: Agents & Intent Routing](#3-core-concepts-agents--intent-routing)
4. [Backend Architecture: FastAPI & Python](#4-backend-architecture-fastapi--python)
5. [Real-World Scenario: End-to-End User Journey](#5-real-world-scenario-end-to-end-user-journey)
6. [Deep Dive: Intent Detection (How AI Understands User Requests)](#6-deep-dive-intent-detection)
7. [Deep Dive: Appointment Agent (Complex Business Logic)](#7-deep-dive-appointment-agent)
8. [Database Design & Persistence](#8-database-design--persistence)
9. [Frontend Architecture: React & User Input](#9-frontend-architecture-react--user-input)
10. [Speech-to-Text Feature: Complex Multi-Layer Integration](#10-speech-to-text-feature)
11. [Error Handling & Resilience Patterns](#11-error-handling--resilience-patterns)
12. [Key Design Patterns Used in Production](#12-key-design-patterns-used-in-production)
13. [Interview Questions You Might Face](#13-interview-questions-you-might-face)
14. [Debugging & Troubleshooting Guide](#14-debugging--troubleshooting-guide)

---

## 1. System Overview & Architecture

### The Big Picture

Patient Assist is a **multi-agent healthcare AI system** that routes user requests to specialized handlers based on intent. Think of it as a smart receptionist that listens to patients and directs them to the right department.

```
┌─────────────────────────────────────────────────────────────┐
│                        USER (React Frontend)                 │
│   Inputs: Text | Voice (🎤) | File Upload (📎)             │
└────────────┬────────────────────────────────────────────────┘
             │ HTTP POST /api/chat
             ↓
┌─────────────────────────────────────────────────────────────┐
│                   FastAPI REST Server (Python)               │
│                                                               │
│  Route 1: Speech-to-Text /api/speech/to-text               │
│           └─→ Audio (WebM) → WAV → Google API → Text       │
│                                                               │
│  Route 2: Chat /api/chat                                    │
│           └─→ Intent Detection → Route to Agent             │
└────────────┬────────────────────────────────────────────────┘
             │ Calls: agent_handle(query, user_context)
             ↓
┌─────────────────────────────────────────────────────────────┐
│              Main Agent Orchestrator (main_agent.py)         │
│                                                               │
│  Decision Point: Detects Intent                             │
│  ├─ "appointment" → Appointment Agent                       │
│  ├─ "health" → Health QA Agent                              │
│  ├─ "lab" → Lab Report Agent                                │
│  ├─ "policy" → Policy FAQ Agent                             │
│  └─ "general" → Fallback to LLM                             │
└────────────┬────────────────────────────────────────────────┘
             │
             ↓
        ┌────────────────┬─────────────────┬──────────────────┐
        │                │                 │                  │
   [Agent 1]        [Agent 2]         [Agent 3]          [Agent 4]
   APPOINTMENTS     HEALTH QA         LAB REPORTS        POLICY FAQ
   - Book appt      - Symptom check   - PDF parse        - Hospital rules
   - Reschedule     - Doctor reco     - Metric extract   - Billing info
   - Cancel         - Health advice   - Abnormality      - Insurance
        │                │                 │                  │
        └────────────────┼─────────────────┼──────────────────┘
                         ↓
                   ┌──────────────┐
                   │   SQLite DB  │
                   │ (Persistence)│
                   └──────────────┘
                         ↓
             HTTP Response back to Frontend
```

### Key Metrics & Statistics

- **4 Specialized Agents** for different healthcare domains
- **5 Database Tables** for data persistence
- **15 Pre-loaded Doctors** with specialties and availability
- **3 Input Methods** (text, voice, file)
- **Real-time Processing** with conversation history tracking
- **Multi-agent Coordination** through a single entry point

---

## 2. Technology Stack & Why These Choices

### Backend (Python Ecosystem)

| Technology              | Role                    | Why Chosen                                       |
| ----------------------- | ----------------------- | ------------------------------------------------ |
| **Python 3.10+**        | Core Language           | Mature AI/ML ecosystem, fast development         |
| **FastAPI**             | REST API Framework      | Modern, async-capable, auto-API docs, type hints |
| **Groq API**            | LLM Provider            | Fast inference (70B tokens/sec), cost-effective  |
| **SpeechRecognition**   | Speech-to-Text          | Uses Google's API, simple Python wrapper         |
| **pydub**               | Audio Format Conversion | Handles WebM→WAV conversion via ffmpeg           |
| **SQLite**              | Database                | Lightweight, file-based, no server setup         |
| **Redis**               | Caching (Optional)      | Fast lookup for conversations & results          |
| **Langchain/Langgraph** | Agent Framework         | Structured agent workflows, tool calling         |

### Frontend (React Stack)

| Technology       | Role          | Why Chosen                                  |
| ---------------- | ------------- | ------------------------------------------- |
| **React 18**     | UI Framework  | Component-based, popular, good dev tools    |
| **Tailwind CSS** | Styling       | Utility-first, responsive, fast prototyping |
| **Web APIs**     | Audio Capture | Native browser APIs (no external lib)       |
| **Fetch API**    | HTTP Client   | Built-in, promise-based                     |

### Infrastructure

- **Running Locally** on http://localhost:8000 (API) & http://localhost:3000 (Frontend)
- **CORS Enabled** for cross-origin requests from React to FastAPI
- **Environment Variables** (.env) for API keys (Groq, OpenAI if used)

---

## 3. Core Concepts: Agents & Intent Routing

### What is an "Agent"?

In AI, an **agent** is a specialized decision-making unit that:

1. Receives input (query)
2. Evaluates options (via LLM or logic)
3. Takes action (database calls, API calls, computations)
4. Returns output (response to user)

**Real-World Analogy:** Imagine a hospital's "command center":

- Receptionist hears your request
- Routes you to: Doctor (health questions), Scheduler (appointments), Lab Tech (reports), Admin (policies)
- Each specialist (agent) has their own expertise & tools
- All report back to the central counter

### Intent Detection: Understanding What the User Wants

The system must answer: **"Is the user asking about appointments, health, lab reports, or policy?"**

**Example Intents:**

```
User: "I have chest pain"           → INTENT: health
User: "Book appointment for tomorrow" → INTENT: appointment
User: "Upload my lab report"        → INTENT: lab
User: "What's the billing policy?"  → INTENT: policy
User: "What time is it?"            → INTENT: general
```

**How It Works:**

1. User query comes in
2. System calls `detect_intent()` function
3. Uses **Groq LLM** to classify (fast, accurate)
4. LLM receives a prompt with examples
5. Returns: `"appointment"` | `"health"` | `"lab"` | `"policy"` | `"general"`
6. Main orchestrator routes based on intent

### Why This Architecture?

**Benefits:**

- ✅ Each agent is **specialized** (good at its domain)
- ✅ Easy to **add new agents** without modifying others
- ✅ **Fault isolation** (if lab agent fails, health agent still works)
- ✅ **Scalable** (can load-balance different agents to different servers)
- ✅ **Testable** (test each agent independently)

---

## 4. Backend Architecture: FastAPI & Python

### File Structure Overview

```
patient_assist/
├── api.py                    # REST API endpoints (entry point)
├── main_agent.py             # Intent routing & orchestration
├── intent.py                 # Intent detection (LLM calls)
├── appointments.py           # Appointment business logic
├── health_agent.py           # Health QA agent
├── lab_agent.py              # Lab report analysis
├── policy.py                 # Policy FAQ agent
├── llm.py                    # LLM helpers & prompts
├── db.py                     # Database initialization
├── doctors.py                # Doctor management
├── users.py                  # User management
├── appointments.py           # Appointment CRUD
├── conversations.py          # Chat history
├── cache.py                  # Redis caching (optional)
└── langgraph_agent.py        # Structured agent workflows
```

### The Entry Point: api.py

**What happens when a user sends a chat message:**

```python
# FastAPI receives HTTP request
POST /api/chat
{
    "query": "book appointment for tomorrow",
    "patient_name": "John Doe",
    "history": [...]
}

# In api.py, this route is defined:
@app.post("/api/chat")
async def chat_endpoint(request: ChatRequest):
    # Step 1: Extract user input
    query = request.query
    patient_name = request.patient_name
    user_id = request.user_id
    history = request.history

    # Step 2: Call the agent
    response = agent_handle(
        query=query,
        user_id=user_id,
        patient_name=patient_name,
        history=history
    )

    # Step 3: Return response
    return {"text": response, "user_id": user_id}
```

**Key FastAPI Concepts:**

- `@app.post()` = decorator that registers an HTTP POST endpoint
- `ChatRequest` = Pydantic model (like a TypeScript interface) that validates incoming JSON
- `async def` = asynchronous function (non-blocking I/O)
- Request/Response automatically converted to/from JSON

### The Orchestrator: main_agent.py

**This is the "brain" of the system.**

```python
def handle(query, history=None, user_id=None, patient_name=None):
    """
    Main entry point. Routes user request to appropriate agent.

    Args:
        query: User's message
        history: Previous conversation messages
        user_id: Logged-in user ID
        patient_name: Name of patient (for appointments)

    Returns:
        str: Response from agent
    """

    # Step 1: Store user context globally (used by appointment parsing)
    global _current_patient_name, _current_user_id
    _current_patient_name = patient_name or "Patient"
    _current_user_id = user_id

    # Step 2: Determine what user wants
    intent = detect_intent(query, history)

    # Step 3: Check if this is follow-up to previous message
    if _is_appointment_followup(query, history):
        # Handle short replies like "yes", "no", "ok"
        return _handle_appointment_followup(query, history)

    # Step 4: Route to appropriate agent based on intent
    if intent == "appointment":
        return _parse_appointment_query(query, history)
    elif intent == "health":
        return _health_agent.query(query)
    elif intent == "lab":
        return _lab_agent.query(query)
    elif intent == "policy":
        return answer_policy_question(query)
    else:  # "general"
        return answer_general(query)
```

**This shows a key pattern: ROUTING**

---

## 5. Real-World Scenario: End-to-End User Journey

### Scenario: Patient Books an Appointment for a Chest Pain Consultation

**Timeline & Code Flow:**

#### Step 1: User Opens App (Frontend)

```javascript
// Chat.jsx - User types in the chat box
const [input, setInput] = useState("");

// User types: "I have chest pain, can you book me an appointment with a cardiologist tomorrow at 2pm?"
setInput(
  "I have chest pain, can you book me an appointment with a cardiologist tomorrow at 2pm?",
);
```

#### Step 2: User Clicks "Send" Button

```javascript
// Frontend sends HTTP request
fetch('http://localhost:8000/api/chat', {
    method: 'POST',
    body: JSON.stringify({
        query: "I have chest pain, can you book me an appointment with a cardiologist tomorrow at 2pm?",
        patient_name: "John Doe",
        user_id: 1,
        history: [...]
    })
})
.then(response => response.json())
.then(data => {
    // Display bot's response in chat
    addMessage("bot", data.text);
});
```

**Network Trace:**

```
USER BROWSER                          FASTAPI SERVER
─────────────────────────────────────────────────────
  │
  │  HTTP POST /api/chat
  ├─────────────────────────→
  │                           (api.py receives request)
  │                           ↓
  │                    (calls agent_handle())
  │
  │  (waiting... ~2-3 seconds)
  │
  │  HTTP 200 OK
  │  {"text": "I've booked your appointment..."}
  │←─────────────────────────
  │
  (React updates UI)
```

#### Step 3: Backend Intent Detection

```python
# main_agent.py → detect_intent()

# Groq API is called with this prompt:
PROMPT = """Classify this message:
"I have chest pain, can you book me an appointment with a cardiologist tomorrow at 2pm?"

Categories: appointment, health, lab, ecg, policy, general

The message mentions:
- "chest pain" (health keyword)
- "book me an appointment" (appointment keyword)
- "tomorrow at 2pm" (appointment keyword)
- "cardiologist" (doctor specialty - appointment keyword)

Since "appointment" keywords are present, intent = "appointment"
"""

# Groq returns: "appointment"
# Main orchestrator now knows: Route to Appointment Agent
```

#### Step 4: Appointment Agent Processes Request

```python
# main_agent.py → _parse_appointment_query(query, history)

def _parse_appointment_query(query):
    # STEP A: Parse the date/time
    query = "I have chest pain, can you book me an appointment with a cardiologist tomorrow at 2pm?"

    datetime_str = _parse_datetime(query)
    # Extracts: "tomorrow at 2pm" → datetime.now() + 1 day, 2:00 PM
    # Returns ISO format: "2026-06-24T14:00:00"

    # STEP B: Extract doctor specialty
    # Regex finds: "cardiologist" in query
    doctor_specialty = "cardiologist"

    # STEP C: Find available doctor
    available_doctors = _appt_mgr.find_doctors_by_specialty(doctor_specialty)
    # Query DB: SELECT * FROM doctors WHERE specialty = 'cardiologist'
    # Result: [
    #   {"id": 5, "name": "Dr. Sarah Chen", "specialty": "cardiologist", ...},
    #   {"id": 12, "name": "Dr. James Wilson", "specialty": "cardiologist", ...}
    # ]

    # STEP D: Check availability
    doctor_id = available_doctors[0]["id"]  # Pick first available
    is_available = _appt_mgr.check_availability(doctor_id, datetime_str)

    # STEP E: Check for duplicates/conflicts
    existing_appts = _appt_mgr.get_patient_appointments(patient_id=1)
    if datetime_str in existing_appts:
        return "You already have an appointment at that time."

    # STEP F: Create appointment
    appointment = _appt_mgr.create_appointment(
        patient_id=1,
        patient_name="John Doe",
        doctor_id=5,
        doctor_name="Dr. Sarah Chen",
        appointment_datetime=datetime_str
    )
    # Inserts into DB:
    # INSERT INTO appointments
    # (patient_id, patient_name, doctor_id, doctor_name, appointment_datetime)
    # VALUES (1, 'John Doe', 5, 'Dr. Sarah Chen', '2026-06-24T14:00:00')

    # STEP G: Return confirmation
    return f"""Your appointment has been confirmed!

Patient: John Doe
Doctor: Dr. Sarah Chen (Cardiologist)
Date: June 24, 2026
Time: 2:00 PM

Confirmation ID: APT-001234"""
```

#### Step 5: Frontend Displays Response

```javascript
// Chat.jsx receives the response
<div className="bot-message">
  "Your appointment has been confirmed! Patient: John Doe Doctor: Dr. Sarah Chen
  (Cardiologist) Date: June 24, 2026 Time: 2:00 PM"
</div>
```

### Why This Design Works

| Aspect                     | Benefit                                                                                         |
| -------------------------- | ----------------------------------------------------------------------------------------------- |
| **Separation of Concerns** | Frontend doesn't know about appointment logic; backend doesn't know about React                 |
| **Stateless Design**       | Each request is independent; no server-side session state needed                                |
| **Error Recovery**         | If appointment creation fails, try another doctor                                               |
| **Extensibility**          | Add new agent by: 1) Create new agent class, 2) Add intent category, 3) Add routing in handle() |

---

## 6. Deep Dive: Intent Detection

### The Intelligence Layer: How AI Understands Intent

This is **your first encounter with AI/LLM** in the system. Understanding this is crucial for interviews.

### What is an LLM?

**LLM = Large Language Model**

Think of it as:

- A sophisticated pattern-matching system trained on vast text
- Predicts "what word comes next" based on context
- Can be prompted to perform tasks (classification, extraction, generation)
- In this app: Uses Groq API (OpenAI alternative, faster)

**Key Advantage:** No need to write hundreds of if-else rules. Just give examples!

### Intent Detection Code Walkthrough

**File: `patient_assist/intent.py`**

```python
def detect_intent(query: str, history: list = None) -> str:
    """
    Classify user query into one of 6 intents.

    Process:
    1. Prepare LLM prompt with examples
    2. Send query + examples to Groq API
    3. Get back intent classification
    4. Return intent label
    """

    # The prompt (instructions + examples for the LLM)
    INTENT_PROMPT = """Classify the user's message into exactly one of these intents:
    - appointment: user wants to book, create, schedule, cancel, reschedule, list, or check appointments with a doctor
    - health: user is asking health questions about symptoms, conditions, or seeking doctor recommendations
    - lab: user is uploading lab reports or asking about lab analysis and results
    - ecg: user is asking about ECG, EKG, electrocardiogram, heart tracing, or cardiac electrical test
    - policy: user is asking about hospital policies, billing, insurance, fees, charges, guidelines, or documents
    - general: any other question

    Examples:
    - "book appointment for ram" → appointment
    - "I have chest pain, which doctor should I see?" → health
    - "upload my lab report" → lab
    - "what is ECG?" → ecg
    - "what are the billing charges?" → policy
    - "what is the weather?" → general

    Respond with ONLY the single intent label (appointment/health/lab/ecg/policy/general), nothing else."""

    # Initialize Groq client
    client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

    # Prepare messages for LLM
    messages = [
        {"role": "system", "content": INTENT_PROMPT},  # Instructions
        {"role": "user", "content": query}              # User's actual message
    ]

    # Call Groq API
    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",  # Fast, cheap model
        messages=messages,
        max_tokens=5,                  # Only need 1 word response
        temperature=0                  # Deterministic (no randomness)
    )

    # Extract the intent label
    label = response.choices[0].message.content.strip().lower()
    # "appointment" or "health" or "lab" or "ecg" or "policy" or "general"

    return label
```

### Example: Intent Detection in Action

**Input Query:**

```
"I have severe chest pain and shortness of breath. Should I see a cardiologist?"
```

**What Happens Inside:**

1. **Prompt is prepared:**

   ```
   System: [INTENT_PROMPT with examples]
   User: I have severe chest pain and shortness of breath. Should I see a cardiologist?
   ```

2. **Sent to Groq API (fast inference server)**

3. **LLM thinks:**

   ```
   - "chest pain" → health-related
   - "should I see a cardiologist" → asking for doctor recommendation
   - This matches the "health" intent example
   - Response: "health"
   ```

4. **Groq returns:**

   ```json
   {
     "choices": [
       {
         "message": {
           "content": "health"
         }
       }
     ]
   }
   ```

5. **main_agent.py receives "health":**

   ```python
   intent = "health"

   if intent == "health":
       return _health_agent.query(query)
   ```

### Why This is Better Than Rules

**Old Approach (Rule-Based):**

```python
def detect_intent_rules(query):
    if "appointment" in query or "book" in query or "schedule" in query:
        return "appointment"
    elif "health" in query or "pain" in query or "doctor" in query:
        return "health"
    # ... endless if-else statements
    # Fails on variations: "doc", "physician", "MD", misspellings
```

**Problems:**

- ❌ Doesn't handle synonyms ("doc" vs "doctor" vs "physician")
- ❌ Doesn't understand context ("I need help" could be anything)
- ❌ Hard to maintain as intents grow
- ❌ Fails on creative phrasings

**New Approach (LLM-Based):**

```python
# Give examples, let LLM generalize
# Handles:
# ✅ "book an appt"
# ✅ "schedule with the doc"
# ✅ "I need to see a physician ASAP"
# All correctly classified as "appointment"
```

### Interview Insight

**Question:** "How would you optimize intent detection?"

**Answer:**

- Cache intents (same query = same intent)
- Use conversation history to disambiguate edge cases
- Add confidence scores (if <0.8, ask user to clarify)
- Use smaller model locally for speed (this app uses Groq, but could use distilled models)
- Batch multiple intents together if possible

---

## 7. Deep Dive: Appointment Agent

### The Most Complex Agent: Why?

Appointments require:

1. **Date/Time Parsing** - "tomorrow 2pm" → ISO format
2. **Doctor Lookup** - Find available doctors by specialty
3. **Conflict Detection** - Prevent double-booking
4. **Flexible Scheduling** - Handle changes, reschedules
5. **Error Recovery** - If first choice unavailable, suggest alternatives
6. **State Management** - Remember previous queries for follow-ups

### Component 1: Date/Time Parsing

**File: `patient_assist/main_agent.py` → `_parse_datetime(text)`**

This is a **regex + logic puzzle**. Understanding this shows you understand:

- Regular expressions (pattern matching)
- Date/time manipulation
- Edge case handling

**Code with Detailed Comments:**

```python
def _parse_datetime(text: str) -> str:
    """
    Convert natural language date/time into ISO format string.

    Examples:
    "tomorrow at 2pm" → "2026-06-24T14:00:00"
    "next Monday 10am" → "2026-06-29T10:00:00"
    "tonight" → "2026-06-23T20:00:00"
    """

    text = text.lower().strip()
    now = datetime.now()

    # ===== STEP 1: Extract relative date =====

    if "today" in text:
        base = now
    elif "tomorrow" in text:
        base = now + timedelta(days=1)
    elif "day after tomorrow" in text:
        base = now + timedelta(days=2)
    elif "next" in text:
        # "next Monday", "next Tuesday", etc.
        day_match = re.search(r"next\s+(monday|tuesday|wednesday|thursday|friday|saturday|sunday)", text)
        if day_match:
            target_day = day_match.group(1)
            days_ahead = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
            target_num = days_ahead.index(target_day)
            current_num = datetime.now().weekday()
            days_ahead_count = (target_num - current_num) % 7
            base = now + timedelta(days=days_ahead_count)
    else:
        # No date specified, default to tomorrow
        base = now + timedelta(days=1)

    # ===== STEP 2: Extract time =====

    # Regex pattern explanation:
    # (\d{1,2})      - 1-2 digits: hour (1-12 or 0-23)
    # (?::(\d{2}))?  - optional colon + 2 digits: minutes
    # \s*            - zero or more spaces
    # ([ap])\.?m\.?  - 'a' or 'p', optional dot, m, optional dot
    # Examples: "2pm", "2:30pm", "2 p.m.", "2:30 a.m."

    time_match = re.search(r"(\d{1,2})(?::(\d{2}))?\s*([ap])\.?m\.?", text)

    if time_match:
        hour = int(time_match.group(1))
        minute = int(time_match.group(2)) if time_match.group(2) else 0
        am_pm = time_match.group(3)  # 'a' or 'p'

        # Convert 12-hour to 24-hour format
        if am_pm == 'p' and hour != 12:
            hour += 12
        elif am_pm == 'a' and hour == 12:
            hour = 0

        # Set time on the base date
        return base.replace(hour=hour, minute=minute, second=0, microsecond=0).isoformat()

    # No specific time found, default to 9 AM
    return base.replace(hour=9, minute=0, second=0, microsecond=0).isoformat()
```

**Example Walkthrough:**

```python
# User says: "I want to book an appointment for tomorrow at 2:30 PM"

text = "tomorrow at 2:30 PM"

# STEP 1: Extract date
"tomorrow" in text → base = now + 1 day = 2026-06-24

# STEP 2: Extract time
re.search(r"(\d{1,2})(?::(\d{2}))?\s*([ap])\.?m\.?", text)
         ↓
         Finds: "2:30 PM"
         Groups: (1)="2", (2)="30", (3)="p"

hour = 2
minute = 30
am_pm = "p"

# Convert to 24-hour
hour = 2 and am_pm == "p" → hour = 2 + 12 = 14

# Combine date + time
return "2026-06-24T14:30:00"
```

### Component 2: Doctor Lookup & Availability Check

**File: `patient_assist/appointments.py`**

```python
class AppointmentManager:
    def find_doctors_by_specialty(self, specialty: str) -> list:
        """
        Find all doctors with matching specialty.

        Example:
        specialty = "cardiologist"
        returns = [
            {"id": 5, "name": "Dr. Sarah Chen", "specialty": "cardiologist", ...},
            {"id": 12, "name": "Dr. James Wilson", "specialty": "cardiologist", ...}
        ]
        """
        conn = sqlite3.connect('db/patient_assist.db')
        cursor = conn.cursor()

        # SQL query (if you're not familiar):
        # SELECT * FROM doctors WHERE specialty = 'cardiologist'
        cursor.execute("""
            SELECT id, name, specialty, phone, email, availability
            FROM doctors
            WHERE LOWER(specialty) LIKE ?
        """, (f"%{specialty.lower()}%",))  # LIKE for partial matches

        doctors = cursor.fetchall()
        conn.close()

        return doctors

    def check_availability(self, doctor_id: int, appointment_datetime: str) -> bool:
        """
        Check if doctor has no conflicting appointments.

        True = available, False = already has appointment at that time
        """
        conn = sqlite3.connect('db/patient_assist.db')
        cursor = conn.cursor()

        # Check if any appointment exists for this doctor at this time
        cursor.execute("""
            SELECT COUNT(*) FROM appointments
            WHERE doctor_id = ? AND appointment_datetime = ?
        """, (doctor_id, appointment_datetime))

        count = cursor.fetchone()[0]
        conn.close()

        return count == 0  # True if no conflict
```

### Component 3: Appointment Creation

```python
def _parse_appointment_query(query: str, history: list = None):
    """
    Full appointment booking workflow.

    This shows the COMPLETE flow from query to database insertion.
    """

    try:
        # ===== PHASE 1: EXTRACT INFORMATION =====

        # Extract when (date/time)
        datetime_str = _parse_datetime(query)

        # Extract who (doctor specialty)
        doctor_specialty_match = re.search(
            r"(?:with\s+)?(?:a\s+)?(\w+(?:\s+\w+)?)\s+(?:doctor|physician|md|dr\.?)",
            query,
            re.IGNORECASE
        )
        doctor_specialty = doctor_specialty_match.group(1) if doctor_specialty_match else "general"

        # Use current patient name (from global context)
        patient_name = _current_patient_name
        patient_id = _current_user_id

        # ===== PHASE 2: FIND DOCTOR =====

        available_doctors = _appt_mgr.find_doctors_by_specialty(doctor_specialty)

        if not available_doctors:
            return f"Sorry, no {doctor_specialty} doctors available. Try: {', '.join([d['specialty'] for d in all_doctors])}"

        # ===== PHASE 3: CHECK CONFLICT =====

        selected_doctor = None
        for doctor in available_doctors:
            if _appt_mgr.check_availability(doctor['id'], datetime_str):
                selected_doctor = doctor
                break

        if not selected_doctor:
            # All doctors busy at this time
            return f"All {doctor_specialty} doctors are busy at {datetime_str}. Try a different time?"

        # ===== PHASE 4: CREATE APPOINTMENT =====

        appointment = _appt_mgr.create_appointment(
            patient_id=patient_id,
            patient_name=patient_name,
            doctor_id=selected_doctor['id'],
            doctor_name=selected_doctor['name'],
            appointment_datetime=datetime_str,
            reason="Scheduled via voice assistant"
        )

        # ===== PHASE 5: RETURN CONFIRMATION =====

        return f"""✅ Appointment Confirmed!

Patient: {patient_name}
Doctor: Dr. {selected_doctor['name']} ({doctor_specialty.capitalize()})
Date: {datetime_str}

Your appointment is scheduled. Please arrive 15 minutes early."""

    except Exception as e:
        # Error recovery: use LLM to provide fallback response
        fallback = llm_answer(f"User wanted to book appointment: {query}. Error: {str(e)}")
        return fallback
```

### Component 4: Handling Follow-ups & Rescheduling

This shows **stateful reasoning** - understanding context from previous messages.

```python
def _is_appointment_followup(query: str, history: list) -> bool:
    """
    Determine if query is a short reply to a previous appointment message.

    Examples:
    Previous bot message: "Dr. Johnson available tomorrow at 2pm?"
    User replies: "yes" → True (this is a follow-up)

    Previous bot message: "You have no appointments"
    User replies: "book one for tomorrow" → False (new intent)
    """

    # Short reply keywords
    short_replies = {"yes", "no", "ok", "sure", "nope", "yeah", "nah"}

    # If query is in short_replies, likely a follow-up
    if query.lower().strip() in short_replies:
        # Check if previous bot message was about appointments
        for msg in reversed(history):
            if msg.get("role") == "bot":
                text = msg.get("text", "").lower()
                if any(w in text for w in ["appointment", "doctor", "confirm"]):
                    return True
                break

    return False

def _handle_appointment_followup(query: str, history: list) -> str:
    """
    Handle short replies like "yes", "no", "ok" in appointment context.
    """
    query_lower = query.lower().strip()

    if query_lower in ("yes", "ok", "sure", "confirm"):
        # User confirmed the appointment
        return "Great! Your appointment is confirmed. You'll receive a reminder 24 hours before."

    elif query_lower in ("no", "nope", "cancel"):
        # User wants to cancel or change
        return "Understood. Would you like to try a different time or doctor?"

    return "I didn't understand. Please clarify."
```

### Interview Question: Appointment Logic

**Question:** "If a patient asks 'book appointment for tomorrow, but if not available, book for the day after', how would you implement this?"

**Answer:**

```python
def _parse_appointment_query_smart(query):
    # Extract primary preference
    primary_dt = _parse_datetime(query.split("but")[0])

    # Extract fallback if exists
    if "but" in query:
        fallback_dt = _parse_datetime(query.split("but")[1])
    else:
        fallback_dt = primary_dt + timedelta(days=1)

    # Try primary first
    doctor = find_available_doctor_at(specialty, primary_dt)
    if doctor:
        book_appointment(doctor, primary_dt)
    else:
        # Fallback to next day
        doctor = find_available_doctor_at(specialty, fallback_dt)
        if doctor:
            book_appointment(doctor, fallback_dt)
        else:
            suggest_alternatives()
```

---

## 8. Database Design & Persistence

### Why SQLite?

| Aspect       | SQLite              | PostgreSQL        | MongoDB            |
| ------------ | ------------------- | ----------------- | ------------------ |
| Setup        | File-based, instant | Server needed     | Server needed      |
| Size         | <1MB                | Heavy             | Heavy              |
| Learning     | Simple SQL          | Full-featured SQL | Document-based     |
| For This App | ✅ Perfect          | Overkill          | Doesn't fit schema |

### Schema (Database Structure)

```sql
-- Users table (manages patient accounts)
CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    email TEXT UNIQUE,
    phone TEXT,
    password_hash TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Doctors table (reference data - 15 doctors pre-loaded)
CREATE TABLE doctors (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    specialty TEXT NOT NULL,
    phone TEXT,
    email TEXT,
    availability TEXT,  -- "Mon-Fri 9am-5pm"
    bio TEXT
);

-- Appointments table (bookings made by patients)
CREATE TABLE appointments (
    id INTEGER PRIMARY KEY,
    patient_id INTEGER,
    patient_name TEXT,
    doctor_id INTEGER,
    doctor_name TEXT,
    appointment_datetime TIMESTAMP,
    reason TEXT,
    status TEXT DEFAULT 'confirmed',  -- confirmed, cancelled, completed
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (patient_id) REFERENCES users(id),
    FOREIGN KEY (doctor_id) REFERENCES doctors(id)
);

-- Conversations table (chat history)
CREATE TABLE conversations (
    id INTEGER PRIMARY KEY,
    user_id INTEGER,
    message_text TEXT,
    role TEXT,  -- 'user' or 'bot'
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

-- Lab Reports table (uploaded PDFs)
CREATE TABLE lab_reports (
    id INTEGER PRIMARY KEY,
    user_id INTEGER,
    file_path TEXT,
    analysis TEXT,  -- extracted metrics & abnormalities
    uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id)
);
```

### CRUD Operations (Create, Read, Update, Delete)

**Example: Creating an Appointment**

```python
# CREATE
conn = sqlite3.connect('db/patient_assist.db')
cursor = conn.cursor()

cursor.execute("""
    INSERT INTO appointments
    (patient_id, patient_name, doctor_id, doctor_name, appointment_datetime, reason, status)
    VALUES (?, ?, ?, ?, ?, ?, ?)
""", (
    1,                          # patient_id
    "John Doe",                 # patient_name
    5,                          # doctor_id
    "Dr. Sarah Chen",           # doctor_name
    "2026-06-24T14:00:00",     # appointment_datetime
    "Chest pain consultation",  # reason
    "confirmed"                 # status
))

conn.commit()  # Save to database
appointment_id = cursor.lastrowid
conn.close()
```

**Example: Reading Appointments**

```python
# READ
conn = sqlite3.connect('db/patient_assist.db')
cursor = conn.cursor()

# Get all appointments for a patient
cursor.execute("""
    SELECT id, doctor_name, appointment_datetime, status
    FROM appointments
    WHERE patient_id = ? AND status = 'confirmed'
    ORDER BY appointment_datetime ASC
""", (1,))

appointments = cursor.fetchall()
# Returns: [(1, 'Dr. Sarah Chen', '2026-06-24T14:00:00', 'confirmed'), ...]

conn.close()
```

**Example: Updating an Appointment**

```python
# UPDATE
conn = sqlite3.connect('db/patient_assist.db')
cursor = conn.cursor()

# Reschedule appointment
cursor.execute("""
    UPDATE appointments
    SET appointment_datetime = ?, status = 'confirmed'
    WHERE id = ? AND patient_id = ?
""", ('2026-06-25T10:00:00', 1, 1))

conn.commit()
conn.close()
```

**Example: Deleting an Appointment**

```python
# DELETE
conn = sqlite3.connect('db/patient_assist.db')
cursor = conn.cursor()

# Cancel appointment
cursor.execute("""
    UPDATE appointments
    SET status = 'cancelled'
    WHERE id = ? AND patient_id = ?
""", (1, 1))

conn.commit()
conn.close()
```

### Python & SQLite Best Practices

**DO:**

```python
# Use parameterized queries (safe from SQL injection)
cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))

# Always close connections
conn.close()

# Use context managers (auto-close)
with sqlite3.connect('db.sqlite') as conn:
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users")
```

**DON'T:**

```python
# String concatenation (SQL injection vulnerability!)
query = f"SELECT * FROM users WHERE id = {user_id}"  # ❌ DANGEROUS

# Forgetting to close
conn = sqlite3.connect('db.sqlite')
cursor = conn.cursor()
# ... forgotten to close conn
```

---

## 9. Frontend Architecture: React & User Input

### Why React?

React is a **JavaScript library for building interactive UIs**. Key concepts:

- **Components** - Reusable UI building blocks
- **State** - Component data that can change
- **Props** - Data passed to components
- **Hooks** - Functions that let you "use" React features (useState, useEffect)
- **JSX** - Looks like HTML, compiles to JavaScript

### Chat Component Walkthrough

**File: `patient-assist-ui/src/Chat.jsx`**

This component handles:

1. Text input
2. File upload
3. Voice recording
4. Message display

**Key Parts:**

```javascript
import React, { useState, useEffect, useRef } from "react";

function Chat() {
  // ===== STATE (data that changes) =====

  // Messages shown in chat
  const [messages, setMessages] = useState([
    { role: "bot", text: "Hello! How can I help?" },
  ]);

  // Text input
  const [input, setInput] = useState("");

  // Is recording?
  const [isRecording, setIsRecording] = useState(false);

  // Selected file for upload
  const [selectedFile, setSelectedFile] = useState(null);

  // Show loading indicator?
  const [isLoading, setIsLoading] = useState(false);

  // MediaRecorder instance (for voice recording)
  const mediaRecorderRef = useRef(null);
  const audioChunksRef = useRef([]);

  // ===== HANDLERS (functions that respond to events) =====

  // When user clicks "Send" button
  const handleSendMessage = async () => {
    if (!input.trim() && !selectedFile) return;

    // Add user message to chat
    setMessages((prev) => [
      ...prev,
      {
        role: "user",
        text: input || "[File uploaded]",
      },
    ]);

    // Clear input
    setInput("");

    // Show loading
    setIsLoading(true);

    // Send to backend
    const response = await fetch("http://localhost:8000/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        query: input,
        patient_name: "John Doe", // From login
        user_id: 1, // From login
        history: messages,
      }),
    });

    // Get response
    const data = await response.json();

    // Add bot message to chat
    setMessages((prev) => [
      ...prev,
      {
        role: "bot",
        text: data.text,
      },
    ]);

    // Hide loading
    setIsLoading(false);
  };

  // When user clicks microphone button to record voice
  const handleStartRecording = async () => {
    // Request microphone access
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true });

    // Create MediaRecorder
    const mediaRecorder = new MediaRecorder(stream);
    mediaRecorderRef.current = mediaRecorder;
    audioChunksRef.current = [];

    // Collect audio chunks
    mediaRecorder.ondataavailable = (event) => {
      audioChunksRef.current.push(event.data);
    };

    // When recording stops
    mediaRecorder.onstop = async () => {
      // Combine chunks into one Blob
      const audioBlob = new Blob(audioChunksRef.current, {
        type: "audio/webm",
      });

      // Send to backend for conversion & transcription
      const formData = new FormData();
      formData.append("file", audioBlob, "audio.webm");

      const response = await fetch("http://localhost:8000/api/speech/to-text", {
        method: "POST",
        body: formData,
      });

      const data = await response.json();

      // Insert transcribed text into input
      setInput(data.text);
    };

    // Start recording
    mediaRecorder.start();
    setIsRecording(true);

    // Auto-stop after 30 seconds
    setTimeout(() => {
      if (mediaRecorder.state === "recording") {
        mediaRecorder.stop();
        setIsRecording(false);
      }
    }, 30000);
  };

  const handleStopRecording = () => {
    mediaRecorderRef.current.stop();
    setIsRecording(false);
  };

  // ===== RENDER (what user sees) =====

  return (
    <div className="chat-container">
      {/* Messages display */}
      <div className="messages">
        {messages.map((msg, idx) => (
          <div key={idx} className={`message ${msg.role}`}>
            {msg.text}
          </div>
        ))}
        {isLoading && <div className="loading">Bot is thinking...</div>}
      </div>

      {/* Input area */}
      <div className="input-area">
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Type message..."
          onKeyPress={(e) => e.key === "Enter" && handleSendMessage()}
        />

        {/* File upload button */}
        <button onClick={() => document.getElementById("fileInput").click()}>
          📎
        </button>
        <input
          id="fileInput"
          type="file"
          accept=".pdf,.txt"
          onChange={(e) => setSelectedFile(e.target.files[0])}
          style={{ display: "none" }}
        />

        {/* Microphone button */}
        <button
          onClick={isRecording ? handleStopRecording : handleStartRecording}
          className={isRecording ? "recording" : ""}
        >
          🎤
        </button>

        {/* Send button */}
        <button onClick={handleSendMessage} disabled={isLoading}>
          📤
        </button>
      </div>
    </div>
  );
}

export default Chat;
```

### React Concepts Explained for Non-Frontend Devs

**State:**

```javascript
const [count, setCount] = useState(0);
// Think of it like:
// let count = 0;
// But React watches for changes and re-renders automatically
```

**Props:**

```javascript
// Parent component
<MessageDisplay text="Hello" role="user" />;

// MessageDisplay component receives props
function MessageDisplay({ text, role }) {
  return <div className={role}>{text}</div>;
}
```

**Event Handlers:**

```javascript
// onClick → function runs when button clicked
<button onClick={handleSendMessage}>Send</button>

// onChange → function runs when input text changes
<input onChange={(e) => setInput(e.target.value)} />
```

---

## 10. Speech-to-Text Feature: Complex Multi-Layer Integration

### The Challenge

Users want to speak queries instead of typing. This requires:

1. **Browser → Audio Capture** (getUserMedia API)
2. **Audio → Transmission** (HTTP POST with audio file)
3. **Format Conversion** (WebM → WAV, handled by ffmpeg)
4. **Speech Recognition** (Audio → Text via Google API)
5. **Insertion Back** (Text → Chat input)

### Layer 1: Frontend Audio Capture

**Browser capabilities:**

```javascript
// getUserMedia = access microphone
navigator.mediaDevices.getUserMedia({ audio: true });
// Returns a "stream" - real-time audio data

// MediaRecorder = record stream to file
const mediaRecorder = new MediaRecorder(stream);

// Supports multiple formats: WebM, Ogg, MP4, WAV
// Different browsers support different formats
```

**Code in Chat.jsx:**

```javascript
const handleSpeechToText = async () => {
  // Step 1: Request microphone
  const stream = await navigator.mediaDevices.getUserMedia({
    audio: {
      echoCancellation: true, // Remove echo
      noiseSuppression: true, // Reduce background noise
      autoGainControl: true, // Normalize volume
    },
  });

  // Step 2: Create recorder
  const mediaRecorder = new MediaRecorder(stream);
  const chunks = [];

  mediaRecorder.ondataavailable = (e) => {
    chunks.push(e.data);
  };

  mediaRecorder.onstop = async () => {
    // Step 3: Combine chunks into audio file
    const audioBlob = new Blob(chunks, { type: "audio/webm" });

    // Step 4: Send to backend
    const formData = new FormData();
    formData.append("file", audioBlob);

    const response = await fetch("http://localhost:8000/api/speech/to-text", {
      method: "POST",
      body: formData,
    });

    const data = await response.json();

    // Step 5: Insert text into input
    setInput(data.text);
  };

  // Step 6: Record for up to 30 seconds
  mediaRecorder.start();
  setTimeout(() => mediaRecorder.stop(), 30000);
};
```

### Layer 2: Backend Audio Processing

**File: `api.py` → `/api/speech/to-text` endpoint**

This is where the complexity lies:

```python
from pydub import AudioSegment  # Audio format conversion
import speech_recognition as sr  # Google Speech API wrapper
import tempfile  # Temporary file handling
import os

@app.post("/api/speech/to-text")
async def speech_to_text(file: UploadFile = File(...)):
    """
    Convert audio (any format) to text via Google's API.

    Flow:
    1. Save uploaded file
    2. Detect format
    3. Convert to WAV (if needed)
    4. Extract audio features
    5. Call Google Speech Recognition
    6. Return text
    """

    try:
        # Step 1: Save uploaded file to temporary location
        with tempfile.NamedTemporaryFile(delete=False, suffix='.webm') as tmp_file:
            contents = await file.read()
            tmp_file.write(contents)
            tmp_path = tmp_file.name

        # Step 2: Convert audio to WAV (if not already)
        # pydub can handle WebM, Ogg, MP4, WAV, etc.
        try:
            # Try to load as-is
            audio = AudioSegment.from_file(tmp_path)
        except Exception:
            # If fails, try detecting format explicitly
            audio = AudioSegment.from_file(tmp_path, format='webm')

        # Convert to WAV format (required by SpeechRecognition)
        wav_path = tmp_path.replace('.webm', '.wav')
        audio.export(wav_path, format='wav')

        # Step 3: Use Google's Speech Recognition API
        recognizer = sr.Recognizer()

        # Load audio file
        with sr.AudioFile(wav_path) as source:
            audio_data = recognizer.record(source)  # Load entire audio

        # Convert audio to text
        try:
            text = recognizer.recognize_google(audio_data)
        except sr.UnknownValueError:
            text = ""  # Couldn't understand
        except sr.RequestError as e:
            text = f"Google API error: {e}"

        # Step 4: Clean up temporary files
        os.remove(tmp_path)
        os.remove(wav_path)

        # Step 5: Return result
        return {
            "success": True,
            "text": text,
            "user_id": 1
        }

    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "text": ""
        }
```

### Why This is Complex

| Aspect             | Challenge                                          | Solution                                        |
| ------------------ | -------------------------------------------------- | ----------------------------------------------- |
| **Format Variety** | Browsers output different formats (WebM, Ogg, MP4) | Detect format, use pydub to convert to WAV      |
| **Audio Quality**  | Noisy recordings fail recognition                  | Frontend: echo cancellation, noise suppression  |
| **Large Files**    | Can't send huge audio files                        | Compress before sending, limit recording length |
| **Error Recovery** | Network failures, API timeouts                     | Try-except blocks, fallback to text input       |
| **Performance**    | Speech API calls are slow (2-3 seconds)            | Don't block UI, show "Converting..." message    |

### Interview Question: Audio Pipeline

**Q: "How would you optimize speech-to-text?"**

**A:**

```python
# Option 1: Stream audio (don't wait for end)
# Send chunks to API as recording happens
# Trade-off: more API calls, but faster results

# Option 2: Cache results
# If same audio uploaded twice, return cached text
# Uses hash of audio file as key

# Option 3: Use local model
# Run offline speech recognition (offline models exist)
# Trade-off: less accurate but faster, works offline

# Option 4: Async processing
# Accept audio, return immediately with job_id
# Poll for results
# User can continue chatting while processing
```

---

## 11. Error Handling & Resilience Patterns

### Why Error Handling Matters

In production, things fail:

- Network timeouts
- Database connections drop
- LLM API returns unexpected response
- User inputs malformed data
- File upload fails

The system must handle these gracefully.

### Pattern 1: Try-Except with Fallback

```python
# In main_agent.py
def handle(query, history=None, user_id=None, patient_name=None):
    try:
        # Normal flow
        intent = detect_intent(query, history)

        if intent == "appointment":
            return _parse_appointment_query(query, history)
        # ... other intents

    except Exception as e:
        # If anything fails, use LLM fallback
        print(f"Error in agent: {e}")

        # Fallback: ask LLM to handle
        fallback = llm_answer(f"""User asked: "{query}"

We encountered an error processing this request.
Please provide a helpful response.""")

        return fallback
```

**Why this works:**

- ✅ Catches unexpected errors
- ✅ Provides graceful degradation
- ✅ Logs errors for debugging
- ✅ Still returns something useful to user

### Pattern 2: Validation Before Processing

```python
def _parse_datetime(text: str) -> str:
    """Parse and validate date/time."""

    # Check for invalid input
    if not text or len(text) > 100:
        return None

    # Parse safely
    try:
        datetime_obj = datetime.fromisoformat(text)
    except ValueError:
        return None

    # Validate range (don't book appointments >2 years out)
    if datetime_obj > datetime.now() + timedelta(days=730):
        return None

    return datetime_obj.isoformat()
```

### Pattern 3: Retry Logic

```python
def call_groq_with_retry(messages, max_retries=3):
    """Call LLM with automatic retry."""

    for attempt in range(max_retries):
        try:
            client = Groq(api_key=os.environ.get("GROQ_API_KEY"))
            response = client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=messages
            )
            return response.choices[0].message.content

        except Exception as e:
            if attempt == max_retries - 1:
                # Last attempt failed
                raise

            # Wait before retrying (exponential backoff)
            import time
            time.sleep(2 ** attempt)  # 1s, 2s, 4s
```

### Pattern 4: Graceful Degradation

```python
def get_doctor_recommendation(symptoms: str) -> str:
    """Recommend doctor specialty."""

    # Try sophisticated approach first
    try:
        # Call LLM for nuanced recommendation
        recommendation = llm_answer(f"Patient has: {symptoms}. Which specialist?")
        return recommendation

    except Exception:
        # Fallback: use simple rule-based approach
        if any(w in symptoms.lower() for w in ["heart", "chest", "cardiac"]):
            return "cardiologist"
        elif any(w in symptoms.lower() for w in ["head", "migraine"]):
            return "neurologist"
        else:
            return "general physician"
```

### Common Exceptions in This App

| Exception                  | Cause                     | Handling                       |
| -------------------------- | ------------------------- | ------------------------------ |
| `sqlite3.OperationalError` | Database locked/corrupted | Retry connection, use WAL mode |
| `groq.APIError`            | LLM API unavailable       | Fallback to rule-based logic   |
| `FileNotFoundError`        | Audio file not found      | Return error message to user   |
| `re.error`                 | Invalid regex pattern     | Try-except with error logging  |
| `json.JSONDecodeError`     | Malformed JSON response   | Validate before parsing        |

---

## 12. Key Design Patterns Used in Production

### Pattern 1: Adapter Pattern (Intent Routing)

**Problem:** Different agents have different interfaces, but they should all be callable the same way.

**Solution:** Create an adapter (main_agent.py) that normalizes calls.

```python
# Without adapter (messy):
if intent == "appointment":
    result = _appt_mgr.create_appointment(...)
elif intent == "health":
    result = _health_agent.query(...)
elif intent == "lab":
    result = _lab_agent.analyze(...)  # Different method name!

# With adapter (clean):
def handle(query, intent):
    return AGENT_MAP[intent](query)

AGENT_MAP = {
    "appointment": _parse_appointment_query,
    "health": _health_agent.query,
    "lab": _lab_agent.query,
    # ...
}
```

### Pattern 2: Singleton Pattern (Database Connection)

**Problem:** Don't want hundreds of database connections.

**Solution:** Create one connection manager, reuse it.

```python
# Singleton approach (exists in appointments.py)
class AppointmentManager:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.conn = sqlite3.connect('db.sqlite')
        return cls._instance

# Usage
appt_mgr = AppointmentManager()
appt_mgr.create_appointment(...)

appt_mgr2 = AppointmentManager()
# Same instance! No new connection created
```

### Pattern 3: Strategy Pattern (Multiple Agents)

**Problem:** Different ways to handle queries, but same interface.

**Solution:** Define strategy (agent interface), swap implementations.

```python
# Base strategy
class Agent:
    def query(self, q: str) -> str:
        raise NotImplementedError

# Concrete strategies
class HealthAgent(Agent):
    def query(self, q: str) -> str:
        # Health-specific logic
        pass

class LabAgent(Agent):
    def query(self, q: str) -> str:
        # Lab-specific logic
        pass

# Usage (in main_agent.py)
def route_to_agent(intent: str, query: str):
    agent = AGENTS[intent]  # Get strategy
    return agent.query(query)
```

### Pattern 4: Factory Pattern (Creating Objects)

**Problem:** Creating complex objects (agents, managers) with lots of configuration.

**Solution:** Factory method encapsulates creation logic.

```python
class AgentFactory:
    @staticmethod
    def create_agent(agent_type: str) -> Agent:
        if agent_type == "health":
            return HealthAgent(
                llm_client=Groq(),
                knowledge_base=load_knowledge(),
                cache=RedisCache()
            )
        elif agent_type == "appointment":
            return AppointmentAgent(
                db=sqlite3.connect('db.sqlite'),
                doctor_manager=DoctorManager()
            )
        # ...

# Usage
agent = AgentFactory.create_agent("health")
```

### Pattern 5: Observer Pattern (Event-Driven)

**Potential pattern** (not fully implemented, but good to know):

```python
# When appointment is created, notify user
class AppointmentManager:
    def __init__(self):
        self.observers = []  # Listeners

    def subscribe(self, observer):
        self.observers.append(observer)

    def create_appointment(self, ...):
        # ... create logic

        # Notify all observers
        for observer in self.observers:
            observer.on_appointment_created(appointment)

# Observers
class EmailNotifier(Observer):
    def on_appointment_created(self, appointment):
        send_email(appointment.patient_email, "Your appointment confirmed...")

class SMSNotifier(Observer):
    def on_appointment_created(self, appointment):
        send_sms(appointment.patient_phone, "Apt confirmed...")

# Usage
manager = AppointmentManager()
manager.subscribe(EmailNotifier())
manager.subscribe(SMSNotifier())
manager.create_appointment(...)  # Sends email AND SMS automatically
```

---

## 13. Interview Questions You Might Face

### System Design Questions

**Q1: "How would you scale this system to handle 1M concurrent users?"**

A:

```
Current: Single FastAPI server on localhost:8000

Scaling approach:
1. Load Balancing
   - Deploy multiple API servers behind Nginx/HAProxy
   - Round-robin requests across servers

2. Database
   - Move from SQLite to PostgreSQL (multi-client)
   - Add read replicas for scaling reads
   - Cache frequently accessed data (Redis)

3. LLM Calls
   - Batch API calls (don't call Groq for every request)
   - Cache intent detection (same query = same intent)
   - Use cheaper/local models for non-critical tasks

4. Async Processing
   - Make long-running tasks async (speech-to-text)
   - Use message queue (RabbitMQ/Kafka)

5. CDN
   - Deploy React frontend on CDN (CloudFlare)
   - Distribute globally
```

**Q2: "How would you handle a spike in traffic (e.g., flu outbreak, everyone booking doctor appointments)?"**

A:

```
1. Auto-scaling
   - Kubernetes auto-scales pods based on CPU/memory

2. Rate limiting
   - Limit requests per user (100/minute)
   - Queue overages

3. Circuit breaker
   - If LLM API down, return cached responses

4. Database optimization
   - Add indexes on frequently queried columns
   - Implement connection pooling

5. Frontend
   - Add loading/queue indicators
   - Graceful degradation (basic form instead of AI)
```

### Code & Architecture Questions

**Q3: "Explain how intent detection works. What would happen if the LLM is down?"**

A:

```
Normal flow:
User query → LLM classifies → Route to agent

If LLM down:
1. First attempt fails (API error)
2. Fallback: Try cached intent from history
3. If no cache: Use rule-based fallback
   - If "book" in query → "appointment"
   - If "pain" in query → "health"
   - If "upload" in query → "lab"
4. If all else fails: Return "Sorry, service temporarily down"

Why fallback needed:
- LLM APIs can go down
- Network can fail
- Need 99.9% uptime
```

**Q4: "Walk through the appointment booking flow. What happens if the doctor is unavailable?"**

A:

```
1. User asks: "Book appointment for tomorrow 2pm with cardiologist"

2. Parse query:
   - Extract time: "tomorrow 2pm" → 2026-06-24T14:00
   - Extract specialty: "cardiologist"
   - Extract patient: current user (e.g., John Doe)

3. Find doctors:
   SELECT * FROM doctors WHERE specialty = 'cardiologist'
   Result: [Dr. Chen, Dr. Wilson, Dr. Patel]

4. Check availability (in order):
   - Dr. Chen at 2026-06-24T14:00? → BOOKED
   - Dr. Wilson at 2026-06-24T14:00? → BOOKED
   - Dr. Patel at 2026-06-24T14:00? → AVAILABLE ✓

5. Create appointment:
   INSERT INTO appointments (patient, doctor, datetime)

6. Return confirmation with Dr. Patel

If ALL doctors booked:
- Suggest alternative times
- Offer telemedicine
- Add to waitlist
```

**Q5: "How does speech-to-text work? What's the bottleneck?"**

A:

```
Flow:
1. Browser: Record audio → WebM format
2. Frontend: Send WebM file to backend
3. Backend:
   - Save to /tmp/audio.webm
   - Convert to WAV (via ffmpeg/pydub)
   - Send to Google Speech API
   - Get back text
   - Return to frontend
4. Frontend: Insert text into input

Bottleneck: Google Speech API call (~2-3 seconds)

Optimization options:
- Stream audio (send chunks as recording happens)
- Use local speech model (offline)
- Cache (if same audio seen before)
- Async (don't block UI)
- Use faster API (like Groq's models, if available)

Current implementation: Simple, works, but slow
Better implementation: Async with streaming
```

### Debugging & Problem-Solving

**Q6: "User says: 'I tried to book an appointment but it didn't work.' How do you debug?"**

A:

````
Systematic debugging:

1. Gather information:
   - What error message did they see?
   - What query did they use?
   - What doctor/time?

2. Check frontend:
   - Open browser console (F12)
   - Check if HTTP request was sent
   - Check response (200 OK? 500 error?)
   - Check network tab for full response

3. Check backend logs:
   - tail -f server.log
   - Look for exceptions/errors
   - Check appointment parsing logic

4. Test manually:
   ```python
   from patient_assist.main_agent import handle
   result = handle("book appointment for tomorrow 2pm with cardiologist")
   print(result)  # See actual response
````

5. Common issues:
   - No doctor with that specialty
   - Malformed query (can't extract time)
   - All doctors booked (suggest alternative)
   - User not logged in (no patient context)
   - Database error (connection failed)

6. Solution hierarchy:
   - Add print statements to trace execution
   - Add logging (not just print)
   - Add monitoring/alerting
   - Write unit tests

````

---

## 14. Debugging & Troubleshooting Guide

### Setup & Running the App

```bash
# Install dependencies
cd /Users/sudhersonjeyakodi/Projects/python/ai-patient-assist
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Start API
python -m uvicorn api:app --reload --port 8000

# In another terminal, start frontend
cd patient-assist-ui
npm start  # Runs on localhost:3000
````

### Common Issues & Solutions

**Issue 1: "ModuleNotFoundError: No module named 'groq'"**

```bash
# Solution: Install missing package
pip install groq

# Or install all requirements
pip install -r requirements.txt
```

**Issue 2: "GROQ_API_KEY not found"**

```bash
# Solution: Create .env file in root directory
echo 'GROQ_API_KEY=your_actual_groq_api_key_here' > .env

# OR use .env.example template
cp .env.example .env
# Then edit .env and add your actual API key

# Verify
cat .env
```

**Issue 3: "Database is locked"**

```python
# SQLite doesn't like concurrent access
# Solution: Use WAL mode (Write-Ahead Logging)

# In db.py, add:
conn = sqlite3.connect('db/patient_assist.db')
conn.execute('PRAGMA journal_mode=WAL')

# Or use context managers to ensure connections close
with sqlite3.connect('db.sqlite') as conn:
    cursor = conn.cursor()
    # ... do work
# Connection auto-closes here
```

**Issue 4: "CORS error: No 'Access-Control-Allow-Origin' header"**

```python
# Frontend can't call backend API
# Solution: CORS is already enabled in api.py

# If still failing, add more origins:
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:8080",  # Add if needed
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### Debugging Tools & Techniques

**1. Python Debugging (pdb)**

```python
# Add breakpoint in code
def _parse_appointment_query(query):
    import pdb; pdb.set_trace()  # Execution pauses here

    # In terminal, you're in Python debugger
    # Commands:
    # n = next line
    # s = step into function
    # c = continue
    # p variable = print variable
    # l = list code
```

**2. Logging (Better than print)**

```python
import logging

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

def handle(query):
    logger.info(f"Received query: {query}")

    try:
        intent = detect_intent(query)
        logger.debug(f"Detected intent: {intent}")
    except Exception as e:
        logger.error(f"Intent detection failed: {e}", exc_info=True)

# View logs
tail -f app.log
```

**3. Browser DevTools (Frontend Debugging)**

```
1. Open http://localhost:3000 in browser
2. Press F12 to open DevTools
3. Go to "Network" tab
4. Send message
5. See HTTP request/response
6. Click on request to view:
   - Request body (what was sent)
   - Response body (what came back)
   - Status code (200/500/etc)
7. Go to "Console" tab
8. See JavaScript errors & logs
```

**4. Testing Individual Components**

```bash
# Test appointment parsing
python << 'EOF'
from patient_assist.main_agent import _parse_appointment_query

result = _parse_appointment_query(
    "book appointment for tomorrow 2pm with cardiologist"
)
print(result)
EOF

# Test intent detection
python << 'EOF'
from patient_assist.intent import detect_intent

intents = [
    "I have chest pain",
    "book appointment",
    "upload lab report",
    "what's the policy?"
]

for q in intents:
    intent = detect_intent(q)
    print(f"{q} → {intent}")
EOF
```

---

## Appendix: Glossary of Terms

| Term         | Definition                       | Example                                   |
| ------------ | -------------------------------- | ----------------------------------------- |
| **LLM**      | Large Language Model (AI system) | Groq llama-3.1, GPT-4                     |
| **Intent**   | What user wants (action/goal)    | "book" = appointment intent               |
| **Agent**    | Specialized AI component         | HealthAgent, AppointmentAgent             |
| **API**      | Interface for communication      | /api/chat, /api/appointments              |
| **REST**     | Web standard for APIs            | GET, POST, PUT, DELETE                    |
| **JSON**     | Data format                      | `{"key": "value"}`                        |
| **Frontend** | User-facing UI                   | React app on localhost:3000               |
| **Backend**  | Server-side logic                | FastAPI on localhost:8000                 |
| **Database** | Persistent data storage          | SQLite tables                             |
| **CORS**     | Cross-origin resource sharing    | Allow frontend to call backend            |
| **Async**    | Non-blocking execution           | `async def`, fast response times          |
| **Regex**    | Pattern matching                 | `r"\d{1,2}am\|pm"` matches times          |
| **Pydantic** | Data validation in Python        | Auto-converts JSON to Python objects      |
| **Groq**     | Fast LLM inference provider      | LLM API calls in milliseconds             |
| **WebM**     | Audio format from browsers       | Browser outputs this when recording       |
| **WAV**      | Uncompressed audio format        | Standard format for SpeechRecognition lib |

---

## Summary: What You've Learned

### Architecture Overview ✅

- Multi-agent system (4 specialized agents)
- Request flows from frontend → API → orchestrator → agent → database
- Each agent is independent & testable

### Technology Stack ✅

- Python/FastAPI for backend
- React for frontend
- SQLite for data
- Groq API for LLM capabilities

### Core Concepts ✅

- **Intent detection** (how system understands user requests)
- **Agent routing** (which agent handles which request)
- **Database design** (how data is stored & retrieved)
- **Error handling** (graceful degradation when things fail)

### Key Patterns ✅

- Adapter pattern (normalize different agents)
- Strategy pattern (swap agent implementations)
- Try-except with fallback (resilience)
- Async operations (non-blocking I/O)

### Speech-to-Text Pipeline ✅

- Browser audio capture → WebM file
- Backend conversion (WebM → WAV)
- Google Speech API transcription
- Text insertion back to input

### Interview Readiness ✅

- Can explain system end-to-end
- Can walk through request flow with code
- Can discuss scaling & optimization
- Can debug & troubleshoot issues
- Understand design patterns & why they matter

---

## Next Steps for Interview Prep

1. **Run the app locally** and trace through a complete flow
2. **Read the code** in priority order:
   - `api.py` (entry point)
   - `patient_assist/main_agent.py` (orchestration)
   - `patient_assist/appointments.py` (business logic)
3. **Modify something** (e.g., add new intent, new doctor specialty)
4. **Debug an issue** (practice with DevTools & Python debugger)
5. **Practice explaining** the system to someone else

Good luck with your interview! 🚀
