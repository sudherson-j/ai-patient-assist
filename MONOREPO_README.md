# Patient Assist AI - Monorepo

A production-ready multi-agent healthcare system combining a React frontend and FastAPI backend in a single repository.

## 📁 Repository Structure

```
ai-patient-assist/
├── backend/                    # Python FastAPI backend
│   ├── api.py                 # Main REST API entry point
│   ├── requirements.txt        # Python dependencies
│   ├── patient_assist/        # Core agents & business logic
│   │   ├── main_agent.py      # Orchestrator & intent routing
│   │   ├── appointments.py    # Appointment management
│   │   ├── health_agent.py    # Health QA agent
│   │   ├── lab_agent.py       # Lab report analysis
│   │   ├── policy.py          # Policy FAQ agent
│   │   ├── intent.py          # Intent detection (LLM)
│   │   ├── llm.py             # LLM interactions (Groq)
│   │   └── [other modules]    # Database, caching, etc.
│   ├── db/                    # SQLite database
│   └── pdf_venv/              # Python virtual environment
│
├── client/                     # React frontend
│   ├── public/                # Static files
│   │   └── index.html
│   ├── src/                   # React components
│   │   ├── App.js             # Root component
│   │   ├── Chat.jsx           # Main chat UI
│   │   ├── Auth.jsx           # Login/signup
│   │   ├── LabUpload.jsx      # Lab report upload
│   │   ├── index.js           # React entry point
│   │   └── index.css          # Tailwind styles
│   ├── package.json           # Node dependencies
│   ├── tailwind.config.js     # Tailwind configuration
│   └── node_modules/          # Installed packages (gitignored)
│
├── docs/                       # Documentation
│   ├── hospital_policy.txt
│   ├── insurance_policy.txt
│   └── ecg_policy.txt
│
├── .env                        # Environment variables (API keys)
├── .gitignore                  # Git ignore rules
└── README.md                   # This file
```

## 🚀 Quick Start

### Prerequisites

- Python 3.10+
- Node.js 16+
- npm or yarn
- Git
- ffmpeg (for audio processing)

### 1. Install System Dependencies

```bash
# macOS
brew install ffmpeg python@3.14 node

# Ubuntu/Debian
sudo apt-get install ffmpeg python3.14 nodejs npm

# Windows
# Download from https://ffmpeg.org/download.html
# Download from https://www.python.org/downloads/
# Download from https://nodejs.org/
```

### 2. Clone & Setup Backend

```bash
cd ai-patient-assist

# Create Python virtual environment
python -m venv pdf_venv
source pdf_venv/bin/activate  # On Windows: pdf_venv\Scripts\activate

# Install Python dependencies
pip install -r requirements.txt
```

### 3. Setup Environment Variables

```bash
# Copy .env template
cp .env.example .env  # (or create manually)

# Edit .env with your API keys
nano .env
# GROQ_API_KEY=your_key_here
# REDIS_URL=your_redis_url (optional)
```

### 4. Initialize Database

```bash
# Database auto-initializes on first API call
# Or manually:
python << 'EOF'
from patient_assist.db import init_db
init_db()
print("✅ Database initialized")
EOF
```

### 5. Start Backend Server

```bash
python -m uvicorn api:app --reload --host 127.0.0.1 --port 8000
# Server runs at http://localhost:8000
# Docs at http://localhost:8000/docs
```

### 6. Setup Frontend (New Terminal)

```bash
cd client

# Install Node dependencies
npm install

# Start development server
npm start
# App runs at http://localhost:3000
```

## 🧪 Testing the App

### Test 1: Login

- Any phone number (10-15 digits)
- Any password (will auto-create demo user)

### Test 2: Chat Features

```
Text: "What is diabetes?"
Voice: Click 🎤 → Speak → Auto-transcribed
File: Upload PDF/TXT lab report → Auto-analyzed
```

### Test 3: Appointments

```
"Book appointment for tomorrow 2pm with cardiologist"
"Cancel my appointment"
"Reschedule to 3pm"
```

## 📚 API Endpoints

### Chat

```bash
POST /api/chat
{
  "query": "What is diabetes?",
  "patient_name": "John Doe",
  "user_id": 1,
  "history": [{role: "user", text: "..."}, ...]
}
```

### Speech-to-Text

```bash
POST /api/speech/to-text
# MultiPart form:
# - file: audio.webm
# - user_id: 1
```

### Lab Report Upload

```bash
POST /api/lab/upload
# MultiPart form:
# - file: report.pdf
# - user_id: 1
```

### Appointments

```bash
POST /api/appointments/create
GET /api/appointments/list?user_id=1
PUT /api/appointments/{id}
DELETE /api/appointments/{id}
```

## 🔧 Development

### Backend

- **Framework:** FastAPI
- **ORM:** SQLite (no external DB needed)
- **LLM:** Groq API (llama-3.1-8b-instant)
- **Async:** uvicorn + async handlers

### Frontend

- **Framework:** React 19
- **Styling:** Tailwind CSS
- **Build:** Create React App (CRA)
- **Audio:** Web Media Recorder API

### Key Files to Modify

**For new agents:**

- Add class to `patient_assist/your_agent.py`
- Add route in `api.py`
- Add intent in `patient_assist/intent.py`
- Add routing in `patient_assist/main_agent.py`

**For new API endpoints:**

- Add route in `api.py` with `@app.post()` / `@app.get()` etc.
- Update React component to call new endpoint
- Add error handling in both backend & frontend

## 📖 Documentation

- **[COMPREHENSIVE_LEARNING_GUIDE.md](COMPREHENSIVE_LEARNING_GUIDE.md)** - Complete learning resource (14 sections, 7500+ words)
- **[DESIGN_DOCUMENT.md](DESIGN_DOCUMENT.md)** - Architecture, database schema, API design
- **[IMPLEMENTATION_STATUS.md](IMPLEMENTATION_STATUS.md)** - Feature checklist & status
- **[TESTING_GUIDE.md](TESTING_GUIDE.md)** - Test scenarios & curl examples
- **[README_DOCS.md](README_DOCS.md)** - Interview talking points

## 🐛 Troubleshooting

### "ModuleNotFoundError: No module named 'groq'"

```bash
source pdf_venv/bin/activate
pip install groq
```

### "CORS error: No 'Access-Control-Allow-Origin'"

- Ensure backend is running (http://localhost:8000)
- Check CORS middleware in `api.py`

### "Database is locked"

```bash
# SQLite locking issue - add to api.py:
# conn.execute('PRAGMA journal_mode=WAL')
```

### "Audio not recording"

- Check browser permissions
- Allow microphone access for localhost:3000
- Try different browser (Chrome > Safari for MediaRecorder)

### "Groq API timeout"

- Check internet connection
- Verify API key in `.env`
- Groq might be rate-limiting (100 reqs/min limit)

## 🚢 Deployment

### Docker Deployment (Optional)

```bash
docker-compose up
# Backend: http://localhost:8000
# Frontend: http://localhost:3000
```

### Production Checklist

- [ ] Use PostgreSQL (not SQLite)
- [ ] Enable HTTPS
- [ ] Setup Redis for caching
- [ ] Use environment-specific .env files
- [ ] Enable rate limiting
- [ ] Add authentication (JWT tokens)
- [ ] Setup logging & monitoring
- [ ] Use production-grade ASGI server (gunicorn)
- [ ] Add CI/CD pipeline

## 📝 License

MIT - Feel free to use for learning & projects

## 🤝 Contributing

1. Create a feature branch: `git checkout -b feature/your-feature`
2. Commit changes: `git commit -m "Add your feature"`
3. Push to branch: `git push origin feature/your-feature`
4. Create Pull Request

## 📞 Support

- Check documentation first
- Review test scenarios in TESTING_GUIDE.md
- Check error logs in `server.log`
- Debug with Python: `python -m pdb api.py`

---

**Happy coding! 🚀**
