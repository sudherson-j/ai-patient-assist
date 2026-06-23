"""Intent classifier using Groq LLM."""
import os

try:
    from groq import Groq
except Exception:
    Groq = None

try:
    from .llm import build_messages
except Exception:
    build_messages = None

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


def detect_intent(query: str, history: list = None) -> str:
    if Groq and os.environ.get("GROQ_API_KEY"):
        try:
            client = Groq(api_key=os.environ.get("GROQ_API_KEY"))
            # Use summarized history (via build_messages) so long conversations
            # don't balloon the token count for a simple intent label
            if build_messages:
                messages = build_messages(query, history, system_prompt=INTENT_PROMPT)
            else:
                messages = [{"role": "system", "content": INTENT_PROMPT}]
                if history:
                    for msg in history[-4:]:
                        role = "user" if msg.get("role") == "user" else "assistant"
                        messages.append({"role": role, "content": msg.get("text", "")})
                messages.append({"role": "user", "content": query})
            response = client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=messages,
                max_tokens=5,
                temperature=0
            )
            label = response.choices[0].message.content.strip().lower()
            if label in ("appointment", "ecg", "policy", "general"):
                return label
        except Exception:
            pass
    return "general"
