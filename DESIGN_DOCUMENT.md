# Healthcare AI Assistant - Complete Design Document

**Date:** June 23, 2026  
**Status:** Implementation Phase  
**Project:** AI Patient Assist - Multi-Agent Healthcare System

---

## Table of Contents

1. [System Architecture](#system-architecture)
2. [Speech-to-Text Input Flow](#speech-to-text-input-flow)
3. [Database Schema](#database-schema)
4. [Multi-Agent System](#multi-agent-system)
5. [Agent Workflows](#agent-workflows)
6. [Data Flow Diagrams](#data-flow-diagrams)
7. [Implementation Guide](#implementation-guide)

---

## Speech-to-Text Input Flow

### Architecture

```
User → Browser Microphone → MediaRecorder → WebM/Ogg Audio → Backend
                                                               ↓
                                                    pydub Format Detection
                                                               ↓
                                                         Convert to WAV
                                                               ↓
                                                   SpeechRecognition Lib
                                                               ↓
                                                    Google Speech API
                                                               ↓
                                                       Text Result
                                                               ↓
                                                   JSON Response → Frontend
                                                               ↓
                                                      Display in Chat Box
```

### Frontend Flow (10 Steps)

1. User clicks 🎤 microphone button
2. Browser requests `getUserMedia({ audio: true })`
3. User grants microphone permission
4. MediaRecorder starts capturing audio stream
5. Audio chunks accumulate in array
6. User stops speaking (manual click or auto after 30s)
7. Chunks combined into Blob (WebM/Ogg format)
8. FormData created with audio blob + user_id
9. POST to `/api/speech/to-text` endpoint
10. Text response inserted into chat input field

### Backend Flow (10 Steps)

1. FastAPI endpoint receives POST request with audio file
2. Read audio blob from request.files
3. Save to temporary file (_.wav, _.webm, etc.)
4. Detect audio format (MIME type)
5. If not WAV, use pydub to convert to WAV
6. Initialize SpeechRecognition recognizer
7. Load audio file with `AudioFile()`
8. Call Google's `recognize_google()` API
9. Delete temporary files
10. Return JSON: `{"success": true, "text": "...", "user_id": ...}`

### Error Handling

- **UnknownValueError** (audio too unclear) → HTTP 400 with message
- **RequestError** (API unavailable) → HTTP 500 service error
- **Format Error** (corrupted file) → HTTP 400 with format guidance
- **Generic Exception** → HTTP 400 with details

### Integration with Other Features

- **Text Input**: Converted speech appears in input field for review/editing
- **File Upload**: Can combine voice + file upload in single Send action
- **Conversation**: Treated like any other user message once submitted
- **History**: Recorded messages stored in conversation_history table

---

## System Architecture

### High-Level System Design

```
┌─────────────────────────────────────────────────────────────────────┐
│                         FRONTEND (React)                             │
│  ┌──────────┬──────────┬──────────┬──────────┐                      │
│  │ Chat UI  │ Schedule │Lab Upl.  │ Settings │                      │
│  └──────────┴──────────┴──────────┴──────────┘                      │
└─────────────────────────────────────────────────────────────────────┘
                              ↓ (HTTP/WebSocket)
┌─────────────────────────────────────────────────────────────────────┐
│                      FastAPI Backend (api.py)                        │
│  ┌────────────────────────────────────────────────────────────────┐ │
│  │              LangGraph Orchestrator Agent                      │ │
│  │  ┌──────────────────────────────────────────────────────────┐ │ │
│  │  │ Query Router & Intent Detector                          │ │ │
│  │  │ Determines which agent to call based on query type      │ │ │
│  │  └──────────────────────────────────────────────────────────┘ │ │
│  └────────────────────────────────────────────────────────────────┘ │
│                                 ↓                                    │
│  ┌──────────────┬──────────────┬──────────────┬──────────────┐      │
│  ↓             ↓              ↓              ↓              │      │
│  ┌──────────┐  ┌───────────┐  ┌──────────┐  ┌──────────┐   │      │
│  │ Health   │  │ Appt      │  │ Lab      │  │ Policy   │   │      │
│  │ QA Agent │  │ Agent     │  │ Analysis │  │ FAQ      │   │      │
│  └──────────┘  └───────────┘  └──────────┘  └──────────┘   │      │
│       ↓              ↓              ↓           ↓            │      │
│    Groq LLM   Appointment DB   PDF Parser  Policy Docs      │      │
│               Doctor/Schedule  PyPDF2                       │      │
│                                                             │      │
└─────────────────────────────────────────────────────────────────────┘
                              ↓ (Database)
┌─────────────────────────────────────────────────────────────────────┐
│                    SQLite Database (patient_assist.db)               │
│  ┌─────────────┬──────────┬──────────┬──────────────┐              │
│  │ users       │ doctors  │ appts    │ lab_reports  │              │
│  │ conversations           (with doctor/schedule)  │              │
│  └─────────────┴──────────┴──────────┴──────────────┘              │
└─────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────┐
│                         External Services                            │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐              │
│  │ Groq LLM API │  │ Redis Cache  │  │ Policy PDFs  │              │
│  │ (Inference)  │  │ (Sessions)   │  │ (docs folder)│              │
│  └──────────────┘  └──────────────┘  └──────────────┘              │
└─────────────────────────────────────────────────────────────────────┘
```

---

## Database Schema

### Tables Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                    USERS & AUTHENTICATION                        │
├─────────────────────────────────────────────────────────────────┤
│ users                                                           │
│  ├─ id (PK)                                                    │
│  ├─ full_name                                                  │
│  ├─ mobile_number (UNIQUE)                                     │
│  ├─ email (UNIQUE)                                             │
│  ├─ password_hash                                              │
│  ├─ date_of_birth                                              │
│  └─ created_at                                                 │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                  HEALTHCARE MANAGEMENT                           │
├─────────────────────────────────────────────────────────────────┤
│ doctors                      appointments      lab_reports      │
│  ├─ id (PK)                  ├─ id (PK)       ├─ id (PK)       │
│  ├─ name                     ├─ user_id (FK)  ├─ user_id (FK)  │
│  ├─ specialty                ├─ patient       ├─ file_name     │
│  ├─ availability             ├─ datetime      ├─ test_type     │
│  └─ email                    ├─ doctor_id(FK) ├─ summary_text  │
│                              ├─ status        ├─ analysis_json │
│                              └─ created_at    └─ abnormal_flags│
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                    CONVERSATION HISTORY                          │
├─────────────────────────────────────────────────────────────────┤
│ conversations                                                   │
│  ├─ id (PK)                                                    │
│  ├─ user_id (FK)                                               │
│  ├─ message_text                                               │
│  ├─ sender_type (user/bot)                                     │
│  └─ created_at                                                 │
└─────────────────────────────────────────────────────────────────┘
```

### Relationships Diagram

```
              users (1)
             / | | \
            /  |  \  \
           /   |   \   \
        (1)  (1) (1) (1)
          /    |   |    \
    conversations appointments lab_reports
                   |
                 (M)
                  |
             doctors (1)

         doctors (1)
            |
          (M)
            |
       appointments (created by doctor)
```

---

## Multi-Agent System

### Agent Architecture

```
┌──────────────────────────────────────────────────────────────────────┐
│              ORCHESTRATOR AGENT (LangGraph-based)                     │
│                                                                        │
│  1. Receive user query                                               │
│  2. Detect intent (health/appt/policy/lab)                          │
│  3. Route to appropriate specialist agent                            │
│  4. Execute agent with context (user_id, history, session_data)      │
│  5. Post-process result (format, validation, logging)                │
│  6. Return to user                                                   │
│                                                                        │
└──────────────────────────────────────────────────────────────────────┘
                    ↓
            ┌───────┴───────┬───────────┬─────────────┐
            ↓               ↓           ↓             ↓
    ┌─────────────┐ ┌──────────┐ ┌────────┐ ┌──────┐
    │   HEALTH    │ │APPOINT.  │ │  LAB   │ │POLICY│
    │  QA AGENT   │ │  AGENT   │ │ANALYSIS│ │AGENT │
    │             │ │          │ │ AGENT  │ │      │
    └─────────────┘ └──────────┘ └────────┘ └──────┘
         ↓               ↓            ↓          ↓
    Groq LLM      Appt Manager   PDF Parser  Policy
    Medical KB    Doctor DB      Metrics     Manager
                  Schedule       Analysis
```

---

## Agent Workflows

### 1. HEALTH QA AGENT

**Purpose:** Answer general health questions, provide symptom guidance

**Input:** User query (health-related)  
**Output:** Health information, when to see doctor, safety warnings

**Workflow:**

```
User Query: "What causes chest pain?"
        ↓
┌──────────────────────────────────────┐
│ 1. Intent Check: Is it health-related? │
│    YES → Continue to step 2           │
└──────────────────────────────────────┘
        ↓
┌──────────────────────────────────────┐
│ 2. Load User Medical History          │
│    - Allergies, past conditions       │
│    - Current medications              │
│    - Lab results                      │
└──────────────────────────────────────┘
        ↓
┌──────────────────────────────────────┐
│ 3. Call Groq LLM with prompt:         │
│    "You are a health info assistant"  │
│    Context: Medical history           │
│    Query: Chest pain causes           │
│    Format: Informative, safe          │
└──────────────────────────────────────┘
        ↓
┌──────────────────────────────────────┐
│ 4. Generate Safety Disclaimer         │
│    "Not a substitute for professional│
│     medical advice. See doctor if..." │
└──────────────────────────────────────┘
        ↓
Output: Informative answer + disclaimer + booking doctor option
```

**Code Pattern:**

```python
def health_qa_agent(query: str, user_id: int):
    # 1. Get user history
    history = get_user_medical_history(user_id)

    # 2. Prepare context
    context = f"""
    Medical History: {history}
    User Query: {query}
    """

    # 3. Call LLM
    response = llm_answer(context)

    # 4. Add disclaimer & button
    return {
        "answer": response,
        "disclaimer": "Not medical advice",
        "action": "Book doctor appointment"
    }
```

---

### 2. APPOINTMENT AGENT

**Purpose:** Book, reschedule, cancel appointments

**Input:** Booking/rescheduling request  
**Output:** Confirmation, appointment details

**Workflow: Book Appointment**

```
User: "Book appointment with cardiologist for tomorrow at 2pm"
        ↓
┌──────────────────────────────────────┐
│ 1. Parse Intent:                     │
│    Action: BOOK                      │
│    Doctor Specialty: Cardiologist    │
│    Time: Tomorrow 2 PM               │
└──────────────────────────────────────┘
        ↓
┌──────────────────────────────────────┐
│ 2. Find Available Doctor:            │
│    SELECT * FROM doctors WHERE       │
│    specialty = "Cardiologist" AND    │
│    availability = "Available"        │
│    → Dr. Smith (ID: 1)               │
└──────────────────────────────────────┘
        ↓
┌──────────────────────────────────────┐
│ 3. Check Doctor's Schedule:          │
│    Find tomorrow 2 PM slot available │
│    Check for conflicts               │
│    ✅ Slot is free                   │
└──────────────────────────────────────┘
        ↓
┌──────────────────────────────────────┐
│ 4. Create Appointment:               │
│    INSERT INTO appointments (        │
│    user_id, patient, datetime,       │
│    doctor_id, status)                │
│    VALUES (...)                      │
│    → Appointment ID: #12345          │
└──────────────────────────────────────┘
        ↓
Output: Confirmation with appointment details and reminders
```

---

### 4. LAB REPORT ANALYSIS AGENT

**Purpose:** Upload PDF lab reports, analyze metrics, flag abnormalities

**Input:** PDF file upload  
**Output:** Summary, metrics, abnormal flags

**Workflow:**

```
User: [Uploads lab_report.pdf]
        ↓
┌──────────────────────────────────────┐
│ 1. Extract Text from PDF             │
│    Use PyPDF2 to read file           │
│    Extract tables, numbers           │
│    Save extracted text               │
└──────────────────────────────────────┘
        ↓
┌──────────────────────────────────────┐
│ 2. Parse Metrics with LLM:           │
│    Prompt: "Extract lab values"      │
│    Input: Extracted PDF text         │
│    Output: JSON with metrics         │
│    Example:                          │
│    {                                 │
│     "glucose": "145 mg/dL",          │
│     "hemoglobin": "12.5 g/dL",       │
│     "cholesterol": "220 mg/dL"       │
│    }                                 │
└──────────────────────────────────────┘
        ↓
┌──────────────────────────────────────┐
│ 3. Flag Abnormal Values:             │
│    Define ranges:                    │
│    - Glucose normal: 70-100          │
│    - Hemoglobin normal: 12-17        │
│    - Cholesterol normal: <200        │
│                                      │
│    Results:                          │
│    ❌ Glucose: 145 (HIGH)            │
│    ✅ Hemoglobin: 12.5 (NORMAL)      │
│    ❌ Cholesterol: 220 (HIGH)        │
└──────────────────────────────────────┘
        ↓
┌──────────────────────────────────────┐
│ 4. Generate Summary with LLM:        │
│    "Your blood glucose is elevated"  │
│    "Your cholesterol is above        │
│     recommended level"               │
│    "Consider consulting your doctor" │
└──────────────────────────────────────┘
        ↓
┌──────────────────────────────────────┐
│ 5. Store in Database:                │
│    INSERT INTO lab_reports (         │
│    user_id, file_name, test_type,    │
│    summary_text, analysis_json,      │
│    abnormal_flags)                   │
│    VALUES (...)                      │
└──────────────────────────────────────┘
        ↓
Output: Summary + flagged metrics + doctor recommendation
```

---

### 5. POLICY FAQ AGENT

**Purpose:** Answer hospital and ECG policy questions

**Input:** Policy question  
**Output:** Relevant policy information

**Workflow:**

```
User: "What are the hospital visiting hours?"
        ↓
┌──────────────────────────────────────┐
│ 1. Load Policy Document:             │
│    PolicyManager.load_policy(        │
│    'hospital')                       │
│    → Reads hospital_policy.txt       │
│    → Contains: visiting hours,       │
│      admission, cancellation, etc.   │
└──────────────────────────────────────┘
        ↓
┌──────────────────────────────────────┐
│ 2. Search Policy with LLM:           │
│    prompt: """                       │
│    Policy text: [Hospital policy]    │
│    Question: Visiting hours?         │
│    Answer only from policy text      │
│    """                               │
│    → LLM extracts relevant section   │
└──────────────────────────────────────┘
        ↓
┌──────────────────────────────────────┐
│ 3. Format and Return:                │
│    "Visiting Hours:                  │
│     • General wards: 9 AM - 8 PM     │
│     • ICU: 11 AM - 1 PM, 4-6 PM      │
│     • Max 2 visitors at a time"      │
└──────────────────────────────────────┘
        ↓
Output: Extracted policy information
```

**Supported Policies:**

- `hospital`: Admission, visiting hours, cancellations, infection control
- `ecg`: Procedure description, preparation, results, costs

---

## Data Flow Diagrams

### Flow 1: User Books Appointment

```
                    USER
                     |
                     | "Book cardiology appointment"
                     ↓
           ┌──────────────────────┐
           │ FastAPI Endpoint     │
           │ POST /api/handle     │
           └──────────────────────┘
                     |
                     ↓
           ┌──────────────────────────┐
           │ Orchestrator Agent       │
           │ detect_intent()          │
           │ Route → Appointment Agent│
           └──────────────────────────┘
                     |
                     ↓
           ┌──────────────────────────────┐
           │ Appointment Manager          │
           │ 1. Parse request             │
           │    - Doctor specialty        │
           │    - Requested time          │
           │ 2. Query doctors table       │
           │ 3. Check availability        │
           │ 4. Resolve doctor_id         │
           └──────────────────────────────┘
                     |
                     ↓
    ┌──────────────────────────────────┐
    │ Check Doctor Schedule            │
    │ SELECT free slots for doctor     │
    │ Verify requested time available  │
    └──────────────────────────────────┘
              |
              ↓
    ┌──────────────────────────────────┐
    │ Create Appointment Record        │
    │ INSERT INTO appointments (       │
    │   user_id, doctor_id, datetime,  │
    │   status='active')               │
    └──────────────────────────────────┘
              |
              ↓
    ┌──────────────────────────────────┐
    │ Return Confirmation to User      │
    │ "✅ Appointment confirmed!       │
    │  Dr. Smith (Cardiologist)        │
    │  Tomorrow at 2:00 PM             │
    │  Booking ID: #456"               │
    └──────────────────────────────────┘
```

### Flow 2: User Uploads Lab Report

```
User: [Selects lab_report.pdf]
                |
                ↓
    ┌────────────────────────────┐
    │ File Upload Endpoint       │
    │ POST /api/lab-report/upload│
    └────────────────────────────┘
                |
                ↓
    ┌──────────────────────────────────┐
    │ Lab Report Analysis Agent        │
    │ process_lab_report()             │
    └──────────────────────────────────┘
                |
         ┌──────┴──────┐
         ↓             ↓
    ┌────────────┐  ┌──────────────────┐
    │Extract PDF │  │Save file to disk │
    │ Text with  │  │/data/uploads/    │
    │ PyPDF2     │  │lab_report_123.pdf│
    └────────────┘  └──────────────────┘
         |
         ↓
    ┌──────────────────────────────┐
    │ Parse Metrics with LLM       │
    │ Prompt: "Extract all values" │
    │ Output: JSON with metrics    │
    └──────────────────────────────┘
         |
         ↓
    ┌──────────────────────────────┐
    │ Flag Abnormal Values         │
    │ Check against reference      │
    │ ranges                       │
    │ Mark: HIGH, NORMAL, LOW      │
    └──────────────────────────────┘
         |
         ↓
    ┌──────────────────────────────┐
    │ Generate Summary with LLM    │
    │ "Your glucose is elevated"   │
    └──────────────────────────────┘
         |
         ↓
    ┌──────────────────────────────┐
    │ Store in Database            │
    │ INSERT INTO lab_reports (    │
    │   user_id, file_name,        │
    │   summary_text,              │
    │   analysis_json,             │
    │   abnormal_flags)            │
    └──────────────────────────────┘
         |
         ↓
    ┌──────────────────────────────┐
    │ Return to User               │
    │ - Summary with key findings  │
    │ - Flagged metrics            │
    │ - Recommendation             │
    └──────────────────────────────┘
```

### Flow 3: User Asks Policy Question

```
User: "What's the ECG procedure?"
                |
                ↓
    ┌──────────────────────────┐
    │ Policy FAQ Agent         │
    │ answer_policy_question() │
    └──────────────────────────┘
                |
                ↓
    ┌──────────────────────────────────┐
    │ Detect Policy Type               │
    │ Check keywords:                  │
    │ "ECG" → policy_type = "ecg"      │
    └──────────────────────────────────┘
                |
                ↓
    ┌──────────────────────────────────┐
    │ Load Policy Document             │
    │ PolicyManager.load_policy("ecg")│
    │ → Reads from docs/ecg_policy.txt │
    └──────────────────────────────────┘
                |
                ↓
    ┌──────────────────────────────────┐
    │ LLM Semantic Search              │
    │ Prompt: """                      │
    │  Policy: [ECG Policy Text]       │
    │  Question: Procedure description?│
    │  Extract relevant sections       │
    │ """                              │
    └──────────────────────────────────┘
                |
                ↓
    ┌──────────────────────────────────┐
    │ Format & Return                  │
    │ - Procedure steps                │
    │ - Preparation                    │
    │ - Costs                          │
    │ - Results timing                 │
    └──────────────────────────────────┘
```

---

## Implementation Guide

### Setup Instructions

1. **Database Setup**

   ```bash
   cd /Users/sudhersonjeyakodi/Projects/python/ai-patient-assist
   python -c "from patient_assist import db; db.init_db()"
   ```

   ✅ Creates tables: users, doctors, appointments, lab_reports, conversations

2. **Policy Files Setup**

   ```bash
   # Policy files are at:
   docs/hospital_policy.txt      # Hospital policies
   docs/insurance_policy.txt     # Insurance policy documentation
   docs/ecg_policy.txt          # ECG procedure guide

   # To use your own PDFs:
   # Replace .txt files with .pdf files
   # System will auto-detect and use them
   ```

3. **Required Dependencies**
   ```bash
   pip install PyPDF2              # For PDF text extraction
   pip install groq                # For LLM inference
   pip install langgraph           # For multi-agent orchestration
   pip install redis               # For session caching
   ```

### Agent Implementation Checklist

- [ ] **Health QA Agent**
  - [ ] Create `health_agent.py`
  - [ ] Implement medical history loading
  - [ ] Add safety disclaimers
  - [ ] Test with sample queries

- [ ] **Appointment Agent**
  - [ ] Already implemented ✅
  - [ ] Test booking functionality
  - [ ] Verify doctor availability checks

- [ ] **Lab Analysis Agent**
  - [ ] Create `lab_agent.py`
  - [ ] PDF extraction with PyPDF2
  - [ ] LLM-based metric parsing
  - [ ] Abnormal value flagging
  - [ ] Summary generation

- [ ] **Policy FAQ Agent**
  - [ ] Create `policy_agent.py`
  - [ ] PolicyManager integration ✅
  - [ ] LLM semantic search
  - [ ] Multi-policy support

### Testing Strategy

```python
# Test Health QA Agent
assert "exercise" in health_agent("What should I do for chest pain?")

# Test Appointment Agent
appt = appointment_agent("Book cardiology appointment tomorrow")
assert "confirmed" in appt.lower()

# Test Lab Analysis Agent
lab_result = lab_agent(pdf_file)
assert "summary" in lab_result
assert "abnormal" in lab_result

# Test Policy Agent
policy_answer = policy_agent("What's ECG procedure?")
assert "procedure" in policy_answer.lower()
```

---

## Summary

This healthcare AI assistant system demonstrates:

- **Multi-agent architecture** for handling diverse healthcare tasks (4 agents)
- **Semantic search** using LLM for policy queries
- **Database normalization** for appointments and lab reports
- **PDF processing** for lab reports and policies
- **Real-time data access** to provide personalized healthcare info

**Next Steps:**

1. Implement each agent module
2. Create API endpoints for each agent
3. Build React components for each feature
4. Integration testing
5. Security hardening (HIPAA compliance)

---

_Document Version 1.0 - June 23, 2026_
