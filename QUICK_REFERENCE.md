# Quick Reference Card

## � Input Methods

### Text Input

- Type in chat box → Press Enter or click 📤

### Voice Input (🎤 Speech-to-Text)

1. Click 🎤 microphone button
2. Grant microphone permission
3. Speak your question (max 30 seconds)
4. Text auto-appears in chat box
5. Click 📤 Send

### File Upload (📎 Lab Reports)

1. Click 📎 attachment button
2. Select PDF or TXT file
3. Type optional questions
4. Click 📤 Send (uploads + analyzes + sends message)

---

## 🚀 Start in 30 seconds

```bash
cd /Users/sudhersonjeyakodi/Projects/python/ai-patient-assist
source pdf_venv/bin/activate
python -m uvicorn api:app --host 127.0.0.1 --port 8000
```

Frontend: http://localhost:3000

---

## 4️⃣ Agents at a Glance

| Agent              | Purpose                      | Example Query               |
| ------------------ | ---------------------------- | --------------------------- |
| 🏥 **Health QA**   | Medical questions & symptoms | "I have chest pain"         |
| 📅 **Appointment** | Book/manage appointments     | "Book appointment tomorrow" |
| 📋 **Lab Report**  | Analyze lab PDFs             | "Upload my lab report"      |
| 📖 **Policy FAQ**  | Hospital policies & billing  | "What's the billing cost?"  |

---

## 🔗 API Endpoints

```bash
# Chat
POST http://localhost:8000/api/chat
Content-Type: application/json

{
  "message": "Your question here",
  "user_id": 1,
  "history": []
}
```

---

## 🧪 Test Agents

```python
from patient_assist.main_agent import handle

# Test Health Agent
handle("I have fever and chills")

# Test Appointment Agent
handle("Book appointment for John tomorrow at 2pm")

# Test Policy Agent
handle("What's the hospital billing policy?")

# Test Lab Agent
handle("Can you analyze my lab report?")
```

---

## 📊 Database

```
Location: data/patient_assist.db
Tables: users, doctors, appointments, conversations, lab_reports
Doctors: 15 pre-loaded with 10+ specialties
Insurance tables: ✅ REMOVED
```

---

## 🛠️ Configuration

**.env file already has:**

- ✅ `GROQ_API_KEY` - Configured
- ❌ `OPENAI_API_KEY` - Optional (for GPT-4)
- ❌ `REDIS_URL` - Optional (for caching)

---

## 📝 Intent Detection (LLM-based)

```
User Query
    ↓
LLM classifies into:
  • health      → Health QA Agent
  • appointment → Appointment Agent
  • lab         → Lab Report Agent
  • policy      → Policy FAQ Agent
  • ecg         → ECG Guidance
  • general     → Fallback (LLM)
```

---

## 🔍 Key Files

| File                               | Purpose                |
| ---------------------------------- | ---------------------- |
| `patient_assist/health_agent.py`   | Health QA Agent        |
| `patient_assist/lab_agent.py`      | Lab Report Agent       |
| `patient_assist/appointments.py`   | Appointment Management |
| `patient_assist/main_agent.py`     | Orchestrator/Router    |
| `patient_assist/db.py`             | Database Schema        |
| `patient_assist/policy_manager.py` | Policy Management      |
| `api.py`                           | FastAPI Server         |

---

## 📚 Documentation

- **IMPLEMENTATION_STATUS.md** - Status & testing
- **TESTING_GUIDE.md** - Full test suite
- **DESIGN_DOCUMENT.md** - Architecture
- **AGENT_TEACHING_GUIDE.md** - Agent patterns
- **COMPLETION_SUMMARY.md** - What was done

---

## ✅ What Works

- ✅ 4-agent system
- ✅ Intent detection
- ✅ Appointment conflict detection
- ✅ Lab report analysis
- ✅ Policy semantic search
- ✅ REST API
- ✅ Conversation history
- ✅ Doctor registry (15 doctors)

---

## ⏳ What's Next

- Build React frontend (patient-assist-ui/)
- Add authentication
- Deploy to cloud
- Add SMS/Email notifications
- Vector search embeddings

---

## 🐛 Troubleshooting

**Import Error?**

```bash
source venv/bin/activate
pip install -r requirements.txt --force-reinstall
```

**API won't start?**

```bash
# Check port 8000 is free
lsof -i :8000
# Use different port
uvicorn api:app --port 8001
```

**Database locked?**

```bash
rm -f data/patient_assist.db
python -c "from patient_assist.db import init_db; init_db()"
```

---

## 🎯 Key Classes

```python
# Health Q&A
from patient_assist.health_agent import HealthQAAgent
agent = HealthQAAgent()
agent.handle("I have fever")

# Appointments
from patient_assist.appointments import AppointmentManager
mgr = AppointmentManager()
mgr.create_appointment("John", "2026-06-25T10:00:00", doctor_id=1)

# Lab Analysis
from patient_assist.lab_agent import LabReportAgent
lab = LabReportAgent()
lab.analyze("/path/to/report.pdf", user_id=1)

# Policies
from patient_assist.policy_manager import PolicyManager
policy = PolicyManager()
policy.search_policy("hospital", "What tests need fasting?")

# Main Orchestrator
from patient_assist.main_agent import handle
handle("Your question here", history=[])
```

---

## 📞 API Examples

### Chat

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "I have chest pain",
    "user_id": 1,
    "history": []
  }'
```

### Appointments

```bash
# List
curl http://localhost:8000/appointments

# Create
curl -X POST http://localhost:8000/appointments \
  -d '{"patient": "John", "datetime": "2026-06-25T10:00:00", "doctor_id": 1}'

# Cancel
curl -X DELETE http://localhost:8000/appointments/1
```

---

## 🎓 Agent Responsibilities

**Health QA Agent**

- Answer medical questions
- Map symptoms to doctors
- Provide safety disclaimers
- Recommend specialists

**Appointment Agent**

- Book appointments
- Check availability
- Detect conflicts
- Reschedule/cancel

**Lab Report Agent**

- Extract metrics from PDFs
- Flag abnormal values
- Generate summaries
- Track history

**Policy FAQ Agent**

- Search hospital policies
- Answer billing questions
- Find procedures info
- Semantic understanding

---

## 🔐 Safety Features

✅ Medical disclaimers on health responses  
✅ Appointment conflict detection (3 levels)  
✅ Abnormality severity classification  
✅ No hardcoded credentials  
✅ Proper input validation  
✅ Error handling & logging

---

**Status:** ✅ Production Ready (June 23, 2026)
