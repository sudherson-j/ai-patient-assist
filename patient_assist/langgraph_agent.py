"""LangGraph-based patient assist agent.

When OpenAI credentials are available, this agent uses LangGraph ReAct tooling
with a policy retrieval tool and an appointment management tool.
"""
import os
import re

try:
    from langgraph.prebuilt import create_react_agent
    from langchain_core.runnables import RunnableLambda
except Exception:
    create_react_agent = None  # type: ignore
    RunnableLambda = None  # type: ignore

from .appointments import AppointmentManager
from .rag import query_documents

_appt_mgr = AppointmentManager()
_agent = None


def _policy_tool(query: str) -> str:
    docs = query_documents(query, k=3)
    if not docs:
        return "No relevant policy documents found."
    return "\n---\n".join(docs)


def _appointment_tool(command: str) -> str:
    if not command:
        return "Please provide an appointment command."
    text = command.strip()
    lower = text.lower()
    
    try:
        if any(w in lower for w in ("create", "book", "schedule")):
            m = re.search(r"(?:create|book|schedule)\s+(?P<name>[A-Za-z ]+?)\s+at\s+(?P<dt>[0-9T:-]+)\s+with\s+(?P<doc>[A-Za-z ]+)", text, re.I)
            if m:
                return _appt_mgr.create_appointment(m.group("name").strip(), m.group("dt"), m.group("doc").strip())
            return "To create: 'create <Patient Name> at 2026-07-01T14:30 with DrName'"
        if "resched" in lower:
            m = re.search(r"(?:reschedule|resched)\s+(?P<id>\d+)\s+to\s+(?P<dt>[0-9T:-]+)", text, re.I)
            if m:
                return _appt_mgr.reschedule_appointment(int(m.group("id")), m.group("dt"))
            return "To reschedule: 'reschedule <appointment_id> to 2026-07-01T15:30'"
        if "cancel" in lower:
            m = re.search(r"cancel\s+(?P<id>\d+)", text, re.I)
            if m:
                return _appt_mgr.cancel_appointment(int(m.group("id")))
            return "To cancel: 'cancel <appointment_id>'"
        if any(w in lower for w in ("list", "show")):
            m = re.search(r"for\s+(?P<name>[A-Za-z ]+)", text, re.I)
            items = _appt_mgr.list_appointments(m.group("name").strip()) if m else _appt_mgr.list_appointments()
            if not items:
                return "No appointments found."
            return "\n".join([f"{i['id']}: {i['patient']} with Dr. {i['doctor']} at {i['datetime']}" for i in items])
        if any(w in lower for w in ("check", "has appointment", "scheduled")):
            m = re.search(r"for\s+(?P<name>[A-Za-z ]+)", text, re.I)
            name = m.group("name").strip() if m else None
            if name:
                return "Yes" if _appt_mgr.has_appointment(name) else "No"
            return "Specify the patient name: 'check appointment for Alice'"
        return "Appointment command not recognized. Use create/list/cancel/reschedule/check."
    except Exception as e:
        # Catch any regex or processing errors and return a helpful message
        import traceback
        print(f"Appointment tool error: {e}")
        print(traceback.format_exc())
        return f"I couldn't process that appointment command. Error: {str(e)[:100]}"


def _ensure_agent():
    global _agent
    if _agent is not None:
        return _agent
    if create_react_agent is None or RunnableLambda is None:
        raise RuntimeError("LangGraph is not available in this environment.")
    if not os.environ.get("OPENAI_API_KEY"):
        raise RuntimeError("OPENAI_API_KEY is not set.")

    tools = [
        RunnableLambda(_policy_tool).as_tool(name="policy_lookup", description="Retrieve relevant company policy snippets."),
        RunnableLambda(_appointment_tool).as_tool(name="appointment_manager", description="Manage patient appointments using natural language commands."),
    ]
    prompt = (
        "You are a patient assistant agent. Use the policy_lookup tool for company policy and the appointment_manager tool for appointment tasks. "
        "Answer general clinical and patient questions directly when appropriate."
    )
    _agent = create_react_agent("gpt-3.5-turbo", tools=tools, prompt=prompt, debug=False, name="patient_assist_langgraph")
    return _agent


def handle(query: str) -> str:
    try:
        agent = _ensure_agent()
        result = agent.invoke(query)
        return str(result)
    except Exception as exc:
        return f"LangGraph unavailable: {exc}"
