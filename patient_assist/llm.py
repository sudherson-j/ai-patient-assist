"""LLM wrapper: try Groq (free) → OpenAI → knowledge base fallback."""
import os
import hashlib

try:
    from groq import Groq
except Exception:
    Groq = None

try:
    import openai
except Exception:
    openai = None

try:
    from .knowledge import answer_general
except Exception:
    def answer_general(q):
        return "I can't answer that right now."

HEALTH_SYSTEM_PROMPT = """You are a healthcare assistant at MedCare hospital. You ONLY answer health and medical related questions.

You help patients with:
- Symptoms, diseases, and medical conditions
- Medications, treatments, and procedures
- Nutrition, fitness, and healthy lifestyle
- Mental health and wellness
- First aid and emergency guidance
- General information about hospital services

STRICT RULES:
- If the question is NOT related to health, medicine, or wellness, respond ONLY with: "I'm a healthcare assistant and can only help with health-related questions. Please ask me about symptoms, conditions, medications, or our hospital services."
- Never answer questions about technology, politics, entertainment, math, coding, or any non-health topic
- Never diagnose conditions definitively — always recommend consulting a doctor
- Keep responses clear, accurate, and compassionate
- IMPORTANT: You are a read-only information assistant. You cannot directly book, reschedule, cancel, or confirm appointments — that is handled by the hospital's booking system automatically when the patient uses the booking commands. Do NOT tell patients you cannot help with appointments; just answer health-related questions.
- Never pretend or claim that an appointment was booked, rescheduled, or cancelled by you"""

# Number of recent messages to keep verbatim — everything older gets summarized
_RECENT_WINDOW = 4
# In-memory cache: history_hash → summary string
_summary_cache: dict = {}


def _hash_history(history: list) -> str:
    """Create a stable hash key for a history snapshot."""
    key = "|".join(f"{m.get('role')}:{m.get('text','')}" for m in history)
    return hashlib.md5(key.encode()).hexdigest()


def _get_groq_client():
    if Groq and os.environ.get("GROQ_API_KEY"):
        return Groq(api_key=os.environ.get("GROQ_API_KEY"))
    return None


def _summarize_history(older_messages: list) -> str:
    """Summarize older conversation turns into a compact context string."""
    if not older_messages:
        return ""

    cache_key = _hash_history(older_messages)
    if cache_key in _summary_cache:
        return _summary_cache[cache_key]

    # Try Redis cache first
    try:
        from .cache import get_redis_cache
        cache = get_redis_cache()
        if cache.is_available():
            cached = cache.redis_client.get(f"summary:{cache_key}")
            if cached:
                _summary_cache[cache_key] = cached
                return cached
    except Exception:
        pass

    # Build transcript for summarization
    transcript = "\n".join(
        f"{'Patient' if m.get('role') == 'user' else 'Assistant'}: {m.get('text', '')}"
        for m in older_messages
    )

    summary = ""
    client = _get_groq_client()
    if client:
        try:
            resp = client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=[
                    {"role": "system", "content": (
                        "Summarize this healthcare chat conversation in 2-3 sentences. "
                        "Focus on: patient name, symptoms mentioned, appointments booked, "
                        "and any unresolved questions. Be concise."
                    )},
                    {"role": "user", "content": transcript}
                ],
                max_tokens=120,
                temperature=0
            )
            summary = resp.choices[0].message.content.strip()
        except Exception:
            # Fallback: simple truncated transcript
            summary = transcript[-400:]

    # Cache result
    _summary_cache[cache_key] = summary
    try:
        from .cache import get_redis_cache
        cache = get_redis_cache()
        if cache.is_available():
            cache.redis_client.setex(f"summary:{cache_key}", 3600, summary)
    except Exception:
        pass

    return summary


def build_messages(query: str, history: list = None, system_prompt: str = None) -> list:
    """Build optimized message list: system + summary + recent + current query."""
    messages = [{"role": "system", "content": system_prompt or HEALTH_SYSTEM_PROMPT}]

    if history and len(history) > _RECENT_WINDOW:
        older = history[:-_RECENT_WINDOW]
        recent = history[-_RECENT_WINDOW:]

        summary = _summarize_history(older)
        if summary:
            messages.append({
                "role": "system",
                "content": f"[Conversation summary so far]: {summary}"
            })
        for msg in recent:
            role = "user" if msg.get("role") == "user" else "assistant"
            messages.append({"role": role, "content": msg.get("text", "")})
    elif history:
        for msg in history:
            role = "user" if msg.get("role") == "user" else "assistant"
            messages.append({"role": role, "content": msg.get("text", "")})

    messages.append({"role": "user", "content": query})
    return messages


def llm_answer(query: str, history: list = None) -> str:
    """Return an LLM-generated health answer using summarized history context."""
    messages = build_messages(query, history)

    client = _get_groq_client()
    if client:
        try:
            response = client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=messages,
                max_tokens=400,
                temperature=0.3
            )
            return response.choices[0].message.content.strip()
        except Exception:
            pass

    if openai and os.environ.get("OPENAI_API_KEY"):
        try:
            openai.api_key = os.environ.get("OPENAI_API_KEY")
            resp = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=messages,
                max_tokens=400,
                temperature=0.3
            )
            return resp.choices[0].message.content.strip()
        except Exception:
            pass

    return answer_general(query)
