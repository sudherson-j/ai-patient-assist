"""Minimal FastAPI app exposing appointments and policy ingestion endpoints."""
import os
from dotenv import load_dotenv
load_dotenv(os.path.join(os.path.dirname(__file__), '.env'))  # Load .env file

from fastapi import FastAPI, HTTPException, File, UploadFile, Form
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List
import tempfile
import os
import speech_recognition as sr
from patient_assist import index_documents, query_documents
from patient_assist.appointments import AppointmentManager
from patient_assist.doctors import DoctorManager
from patient_assist.users import UserManager
from patient_assist.conversations import ConversationManager
from patient_assist.cache import get_redis_cache
from patient_assist.main_agent import handle as agent_handle
from patient_assist.db import init_db
from patient_assist.lab_agent import LabReportAgent

app = FastAPI(title="Patient Assist API")

# Initialize database on startup
init_db()

# Initialize Redis cache
_cache = get_redis_cache()

# Enable CORS for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

_appt = AppointmentManager()
_doctors = DoctorManager()
_users = UserManager()
_conversations = ConversationManager(use_cache=True)
_lab_agent = LabReportAgent()

class AppointmentIn(BaseModel):
    patient: str
    datetime: str
    doctor: str

class PolicyIn(BaseModel):
    docs: List[str]

class ChatRequest(BaseModel):
    query: str
    patient_name: str = "Patient"
    mobile_number: str = None
    history: list = []  # list of {role: 'user'|'bot', text: str}

class SignupRequest(BaseModel):
    full_name: str
    mobile_number: str
    email: str
    date_of_birth: str
    password: str

class LoginRequest(BaseModel):
    mobile_number: str
    password: str

@app.post('/api/auth/signup')
def signup(request: SignupRequest):
    """Handle patient signup."""
    result = _users.signup(
        request.full_name,
        request.mobile_number,
        request.email,
        request.date_of_birth,
        request.password
    )
    if not result["success"]:
        raise HTTPException(status_code=400, detail=result["message"])
    return result

@app.post('/api/auth/login')
def login(request: LoginRequest):
    """Handle patient login."""
    result = _users.login(request.mobile_number, request.password)
    if not result["success"]:
        raise HTTPException(status_code=401, detail=result["message"])
    return result

@app.get('/api/auth/user/{mobile_number}')
def get_user(mobile_number: str):
    """Get user details by mobile number."""
    user = _users.get_user(mobile_number)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    # Don't return password hash
    user.pop('password_hash', None)
    return user

@app.post('/api/chat')
def chat(request: ChatRequest):
    """Handle chat requests from the React frontend."""
    try:
        response = agent_handle(
            request.query, 
            history=request.history,
            user_id=getattr(request, 'user_id', None),
            patient_name=getattr(request, 'patient_name', None)
        )
        return {"response": response}
    except Exception as e:
        import traceback
        import re as regex_module
        
        error_msg = str(e)
        
        # Handle regex "no such group" errors gracefully
        if "no such group" in error_msg.lower():
            # Fallback to simple LLM query without regex processing
            try:
                from .patient_assist.llm import llm_answer
                response = llm_answer(request.query)
                return {"response": response}
            except:
                return {"response": "I'm having trouble processing that. Could you rephrase your question?"}
        
        # Log the full error for debugging
        print(f"Chat error: {error_msg}")
        print(traceback.format_exc())
        
        raise HTTPException(status_code=500, detail=error_msg if len(error_msg) < 200 else "An error occurred processing your request")

@app.post('/appointments')
def create_appointment(a: AppointmentIn):
    res = _appt.create_appointment(a.patient, a.datetime, a.doctor)
    if res.startswith('Invalid'):
        raise HTTPException(status_code=400, detail=res)
    return {"result": res}

@app.get('/appointments')
def list_appointments(patient: str = None):
    return _appt.list_appointments(patient)

@app.post('/appointments/{id}/cancel')
def cancel_appointment(id: int):
    return {"result": _appt.cancel_appointment(id)}

@app.post('/policies')
def ingest_policies(p: PolicyIn):
    index_documents(p.docs)
    return {"indexed": len(p.docs)}

@app.get('/policies/search')
def search_policies(q: str):
    return query_documents(q)

# ========== Doctor Endpoints ==========

@app.get('/api/db/doctors')
def get_all_doctors():
    """Get all doctors with their details."""
    return _doctors.list_doctors()

@app.get('/api/db/doctors/available')
def get_available_doctors():
    """Get all available doctors."""
    return _doctors.get_available_doctors()

@app.get('/api/db/doctors/specialty/{specialty}')
def get_doctors_by_specialty(specialty: str):
    """Get doctors by specialty."""
    return _doctors.get_doctors_by_specialty(specialty)

@app.get('/api/db/doctors/search')
def search_doctors(q: str):
    """Search doctors by name or specialty."""
    return _doctors.search_doctors(q)

@app.get('/api/db/doctors/{name}')
def get_doctor_by_name(name: str):
    """Get specific doctor by name."""
    doctor = _doctors.get_doctor(name)
    if not doctor:
        raise HTTPException(status_code=404, detail=f"Doctor {name} not found")
    return doctor

# ========== Appointment Endpoints ==========

@app.get('/api/db/appointments')
def get_all_appointments():
    """Get all appointments."""
    return _appt.list_appointments()

@app.get('/api/db/status')
def db_status():
    """Check database and API status."""
    total_doctors = len(_doctors.list_doctors())
    total_appointments = len(_appt.list_appointments())
    total_users = len(_users.list_all_users())
    cache_stats = _cache.get_cache_stats() if _cache else {"status": "offline"}
    
    return {
        "status": "connected",
        "database": "patient_assist.db",
        "total_users": total_users,
        "total_doctors": total_doctors,
        "total_appointments": total_appointments,
        "cache": cache_stats,
        "endpoints": {
            "auth_signup": "/api/auth/signup",
            "auth_login": "/api/auth/login",
            "auth_user": "/api/auth/user/{mobile_number}",
            "users_list": "/api/db/users",
            "doctors": "/api/db/doctors",
            "doctors_available": "/api/db/doctors/available",
            "doctors_by_specialty": "/api/db/doctors/specialty/{specialty}",
            "search_doctors": "/api/db/doctors/search?q=name",
            "appointments": "/api/db/appointments",
            "cache_stats": "/api/cache/stats",
            "api_docs": "/docs"
        }
    }

@app.get('/api/db/users')
def get_all_users():
    """Get all registered users (admin endpoint)."""
    return _users.list_all_users()


# ========== Conversation/History Endpoints ==========

class MessageRequest(BaseModel):
    user_id: int
    message_text: str
    sender_type: str  # 'user' or 'bot'

@app.post('/api/conversation/save')
def save_message(message: MessageRequest):
    """Save a message to conversation history."""
    result = _conversations.save_message(
        user_id=message.user_id,
        message_text=message.message_text,
        sender_type=message.sender_type
    )
    if not result.get("success"):
        raise HTTPException(status_code=400, detail=result.get("error"))
    return result

@app.get('/api/conversation/history/{user_id}')
def get_conversation_history(user_id: int, limit: int = 100):
    """Get conversation history for a user."""
    messages = _conversations.get_conversation_history(user_id, limit)
    return {"user_id": user_id, "messages": messages, "total": len(messages)}

@app.get('/api/conversation/stats/{user_id}')
def get_conversation_stats(user_id: int):
    """Get statistics about a user's conversations."""
    stats = _conversations.get_user_conversation_stats(user_id)
    return {"user_id": user_id, **stats}

@app.delete('/api/conversation/clear/{user_id}')
def clear_conversation(user_id: int):
    """Clear all messages for a user."""
    result = _conversations.delete_conversation(user_id)
    return result

@app.get('/api/conversation/search/{user_id}')
def search_conversation(user_id: int, q: str):
    """Search user's conversation history."""
    messages = _conversations.search_conversations(user_id, q)
    return {"user_id": user_id, "search_term": q, "messages": messages, "total": len(messages)}


# ========== Cache Management Endpoints ==========

@app.get('/api/cache/stats')
def get_cache_stats():
    """Get Redis cache statistics."""
    stats = _cache.get_cache_stats() if _cache else {"status": "offline"}
    return stats

@app.get('/api/cache/user/{user_id}')
def get_user_cache_info(user_id: int):
    """Get cache info for specific user."""
    cache_size = _cache.get_user_cache_size(user_id) if _cache and _cache.is_available() else 0
    return {
        "user_id": user_id,
        "cache_size": cache_size,
        "cached_messages": cache_size,
        "cache_available": _cache.is_available() if _cache else False
    }

@app.post('/api/cache/clear/{user_id}')
def clear_user_cache(user_id: int):
    """Clear cache for specific user."""
    if not _cache or not _cache.is_available():
        raise HTTPException(status_code=503, detail="Cache service unavailable")
    
    success = _cache.clear_user_cache(user_id)
    return {"user_id": user_id, "cleared": success}

@app.post('/api/cache/flush')
def flush_all_cache():
    """Flush entire cache (admin only)."""
    if not _cache or not _cache.is_available():
        raise HTTPException(status_code=503, detail="Cache service unavailable")
    
    success = _cache.flush_all()
    return {"flushed": success, "warning": "All cached data has been cleared"}


# ========== Lab Report Endpoints ==========

@app.post('/api/lab/upload')
async def upload_lab_report(file: UploadFile = File(...), user_id: int = Form(...)):
    """Upload and analyze a lab report (PDF or TXT)."""
    
    try:
        # Create temp file
        with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(file.filename)[1]) as tmp:
            contents = await file.read()
            tmp.write(contents)
            tmp_path = tmp.name
        
        # Analyze the report
        result = _lab_agent.analyze(tmp_path, user_id)
        
        # Clean up temp file
        os.unlink(tmp_path)
        
        # Check if analysis was successful
        if not result.get("success"):
            raise HTTPException(status_code=400, detail=result.get("error", "Unknown error analyzing report"))
        
        return {
            "success": True,
            "user_id": user_id,
            "filename": file.filename,
            "report_id": result.get("report_id"),
            "summary": result.get("summary", ""),
            "metrics": result.get("metrics", []),
            "abnormalities": result.get("abnormalities", []),
            "total_tests": result.get("total_tests", 0),
            "abnormal_count": result.get("abnormal_count", 0)
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to analyze report: {str(e)}")

@app.get('/api/lab/history/{user_id}')
def get_lab_history(user_id: int):
    """Get lab report history for a user."""
    try:
        reports = _lab_agent.get_report_history(user_id)
        return {
            "success": True,
            "user_id": user_id,
            "reports": reports,
            "total": len(reports)
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to fetch history: {str(e)}")

# ========== Speech Recognition Endpoints ==========

@app.post('/api/speech/to-text')
async def speech_to_text(audio: UploadFile = File(...), user_id: int = Form(...)):
    """Convert speech audio to text."""
    try:
        from pydub import AudioSegment
        import io
        
        # Read audio file
        contents = await audio.read()
        
        if not contents:
            raise HTTPException(status_code=400, detail="Empty audio file")
        
        # Try to detect and convert audio format
        try:
            # Try direct processing first
            recognizer = sr.Recognizer()
            
            # Save temp file for SpeechRecognition
            with tempfile.NamedTemporaryFile(delete=False, suffix='.wav') as tmp:
                tmp.write(contents)
                tmp_path = tmp.name
            
            try:
                with sr.AudioFile(tmp_path) as source:
                    audio_data = recognizer.record(source)
                text = recognizer.recognize_google(audio_data)
                os.unlink(tmp_path)
                
                return {
                    "success": True,
                    "text": text,
                    "user_id": user_id
                }
            except sr.UnknownValueError:
                os.unlink(tmp_path)
                raise HTTPException(status_code=400, detail="Could not understand audio. Please speak clearly.")
            except sr.RequestError as e:
                os.unlink(tmp_path)
                raise HTTPException(status_code=500, detail=f"Speech recognition service error: {str(e)}")
            except Exception as e:
                # Try converting with pydub
                print(f"Direct audio reading failed, trying pydub conversion: {e}")
                os.unlink(tmp_path)
                
                # Try to convert with pydub
                try:
                    audio_bytes = io.BytesIO(contents)
                    
                    # Try detecting format from content
                    try:
                        sound = AudioSegment.from_file(audio_bytes, format="webm")
                    except:
                        try:
                            audio_bytes.seek(0)
                            sound = AudioSegment.from_file(audio_bytes, format="ogg")
                        except:
                            try:
                                audio_bytes.seek(0)
                                sound = AudioSegment.from_file(audio_bytes, format="mp3")
                            except:
                                audio_bytes.seek(0)
                                sound = AudioSegment.from_file(audio_bytes)
                    
                    # Export as WAV to temp file
                    with tempfile.NamedTemporaryFile(delete=False, suffix='.wav') as tmp:
                        sound.export(tmp.name, format="wav")
                        converted_path = tmp.name
                    
                    # Now process with speech recognition
                    with sr.AudioFile(converted_path) as source:
                        audio_data = recognizer.record(source)
                    
                    text = recognizer.recognize_google(audio_data)
                    os.unlink(converted_path)
                    
                    return {
                        "success": True,
                        "text": text,
                        "user_id": user_id
                    }
                    
                except sr.UnknownValueError:
                    if os.path.exists(converted_path):
                        os.unlink(converted_path)
                    raise HTTPException(status_code=400, detail="Could not understand audio. Please speak clearly.")
                except sr.RequestError as e:
                    if os.path.exists(converted_path):
                        os.unlink(converted_path)
                    raise HTTPException(status_code=500, detail=f"Speech recognition service error: {str(e)}")
                except Exception as e:
                    if 'converted_path' in locals() and os.path.exists(converted_path):
                        os.unlink(converted_path)
                    raise HTTPException(status_code=400, detail=f"Could not process audio format: {str(e)}")
        
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Failed to process audio: {str(e)}")
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error: {str(e)}")
