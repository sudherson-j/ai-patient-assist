# Patient Assist AI Agent

A production-ready multi-agent healthcare system with 4 specialized agents for patient assistance.

## ✅ Features (100% Implemented)

### **4 Specialized Agents**

- 🏥 **Health QA Agent** - Medical questions, symptom checking, doctor recommendations
- 📅 **Appointment Agent** - Book, cancel, reschedule with conflict detection
- 📋 **Lab Report Agent** - PDF analysis, metric extraction, abnormality flagging
- 📖 **Policy FAQ Agent** - Hospital policy search with semantic understanding

### **Smart Input Methods**

- ⌨️ **Text Chat** - Traditional typing in chat box
- 🎤 **Speech-to-Text** - Voice recording with Google's API conversion
- 📎 **File Upload** - Lab reports (PDF/TXT) with automatic analysis
- **Multi-input Workflow** - Combine voice + file + text in single Send action

### **Database & Persistence**

- SQLite with 5 core tables
- Conversation history tracking
- 15 pre-loaded doctors with specialties
- Appointment conflict detection
- Lab report storage with history

### **REST API**

- FastAPI with CORS enabled
- Real-time chat endpoint
- Appointment management endpoints
- Lab report analysis (`POST /api/lab/upload`)
- Speech-to-text conversion (`POST /api/speech/to-text`)

## Quick Start

### 1. Install & Setup

```bash
cd /Users/sudhersonjeyakodi/Projects/python/ai-patient-assist
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Start API Server

```bash
uvicorn api:app --reload --port 8000
```

Server runs at: http://localhost:8000

### 3. Test Agents

```bash
python << 'EOF'
from patient_assist.main_agent import handle

# Test Health Agent
print(handle("I have chest pain, which doctor should I see?"))

# Test Appointment Agent
print(handle("Book appointment for John tomorrow at 2pm"))

# Test Policy Agent
print(handle("What is the hospital billing policy?"))
EOF
```

## 📚 Documentation

- **[IMPLEMENTATION_STATUS.md](IMPLEMENTATION_STATUS.md)** - Complete status & testing guide
- **[DESIGN_DOCUMENT.md](DESIGN_DOCUMENT.md)** - System architecture & database schema
- **[AGENT_TEACHING_GUIDE.md](AGENT_TEACHING_GUIDE.md)** - Agent patterns & implementation examples
- **[README_DOCS.md](README_DOCS.md)** - Interview talking points

## 🏗️ Architecture

```
User Query
    ↓
[Intent Detector] → Detects: appointment/health/lab/ecg/policy/general
    ↓
[Main Orchestrator] → Routes to specialized agent
    ↓
    ├→ Health QA Agent (medical questions)
    ├→ Appointment Agent (booking/management)
    ├→ Lab Report Agent (PDF analysis)
    └→ Policy FAQ Agent (hospital policies)
    ↓
[Database] → SQLite for persistence
    ↓
[Response] → Formatted with safety disclaimers
```

## 🔌 API Endpoints

### Chat

```
POST /chat
{
  "message": "I have fever",
  "user_id": 1,
  "history": []
}
```

### Appointments

```
POST /appointments       - Create appointment
GET /appointments        - List all
GET /appointments/{id}   - Get specific
DELETE /appointments/{id} - Cancel
```

## 🧠 Agent Details

### Health QA Agent

- Symptom-to-specialty mapping
- Doctor availability checking
- Medical disclaimer on all responses
- LLM fallback for complex questions

### Appointment Agent

- **3-level conflict detection:**
  1. No duplicate appointments
  2. No time conflicts with other doctors
  3. Doctor availability check
- Natural language datetime parsing
- Formatted responses with booking IDs

### Lab Report Agent

- PDF text extraction (PyPDF2)
- LLM-based metric parsing
- 20+ normal value ranges
- Abnormality flagging with severity
- Clinical summary generation

### Policy FAQ Agent

- Semantic search from hospital_policy.txt
- Multi-format support (PDF, TXT)
- Cached policy loading
- LLM-powered Q&A

## ⚙️ Configuration

### Environment Variables (.env)

```
GROQ_API_KEY=gsk_...     # Required for LLM
OPENAI_API_KEY=sk-...    # Optional for GPT-4
REDIS_URL=redis://...    # Optional for caching
```

### Database

- Location: `data/patient_assist.db`
- Auto-initialized on first run
- 5 core tables (insurance tables removed)

## 🧪 Testing

Run comprehensive test suite:

```bash
python << 'EOF'
from patient_assist.health_agent import HealthQAAgent
from patient_assist.appointments import AppointmentManager
from patient_assist.lab_agent import LabReportAgent
from patient_assist.policy_manager import PolicyManager

# Test each agent
health = HealthQAAgent()
print(health.handle("I have chest pain"))

appt = AppointmentManager()
print(appt.create_appointment("John", "2026-06-25T10:00:00", 1))

lab = LabReportAgent()
print(lab.get_report_history(1))

policy = PolicyManager()
print(policy.search_policy("hospital", "ECG procedure"))
EOF
```

## 📊 Database Schema

| Table         | Purpose            | Key Columns                            |
| ------------- | ------------------ | -------------------------------------- |
| users         | Patient profiles   | id, full_name, email, dob              |
| doctors       | Doctor information | id, name, specialty, availability      |
| appointments  | Booking records    | id, user_id, doctor_id, datetime       |
| lab_reports   | Uploaded reports   | id, user_id, file_name, analysis_json  |
| conversations | Chat history       | id, user_id, message_text, sender_type |

**Removed:** insurance_plans, user_insurance, insurance_claims

## 🚀 Deployment

### Development

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn api:app --reload
```

### Production

```bash
gunicorn -w 4 -k uvicorn.workers.UvicornWorker api:app
```

## 📋 Intent Classification

| Intent      | Description                 | Example                |
| ----------- | --------------------------- | ---------------------- |
| health      | Health questions & symptoms | "I have fever"         |
| appointment | Booking management          | "Book appointment"     |
| lab         | Lab report analysis         | "Analyze my report"    |
| ecg         | ECG-specific guidance       | "What is ECG?"         |
| policy      | Hospital policies           | "What's your billing?" |
| general     | Fallback                    | Unknown queries        |

## 🔄 Status

- ✅ 4/4 Agents Implemented
- ✅ Database Schema Complete
- ✅ REST API Complete
- ✅ Intent Detection Working
- ✅ Documentation Complete
- ⏳ Frontend (Next: React UI)

## 📞 Support

1. Check [IMPLEMENTATION_STATUS.md](IMPLEMENTATION_STATUS.md) for detailed guides
2. Review [DESIGN_DOCUMENT.md](DESIGN_DOCUMENT.md) for architecture
3. See [AGENT_TEACHING_GUIDE.md](AGENT_TEACHING_GUIDE.md) for patterns
4. Verify `.env` has correct API keys

---

**Last Updated:** 2026-06-23 | **Status:** Production Ready
