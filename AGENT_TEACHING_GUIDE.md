# Healthcare AI Assistant - Agent Implementation Guide

## Step-by-Step Agent Teaching & Scenario Walkthroughs

**Date:** June 23, 2026  
**Audience:** Developers learning the multi-agent system

---

## Table of Contents

1. [Agent Concept Overview](#agent-concept-overview)
2. [Orchestrator Agent Deep Dive](#orchestrator-agent-deep-dive)
3. [Agent Implementation Templates](#agent-implementation-templates)
4. [Real-World Scenario Walkthroughs](#real-world-scenario-walkthroughs)
5. [Common Patterns & Pitfalls](#common-patterns--pitfalls)

---

## Agent Concept Overview

### What is an Agent?

An **agent** is a module that:

1. **Receives** a specific type of user request
2. **Processes** it using specialized logic + data
3. **Returns** a formatted result

```
Agent = Input Router + Business Logic + Database Queries + LLM Integration + Output Formatter
```

### Why Multiple Agents?

```
❌ Monolithic Approach:
   Large main handler → if "health" then ... else if "appointment" then ...
   Problem: Complex, hard to maintain, unclear responsibility

✅ Agent Approach:
   Orchestrator → Routes to appropriate specialist agent
   Benefit: Clear, maintainable, easy to extend
```

---

## Orchestrator Agent Deep Dive

### How the Orchestrator Works

The orchestrator is the **router** - it directs user queries to the right specialist agent.

```python
# PSEUDO CODE: How Orchestrator Works

class OrchestratorAgent:
    def __init__(self):
        self.health_agent = HealthQAAgent()
        self.appointment_agent = AppointmentAgent()
        self.lab_agent = LabReportAgent()
        self.policy_agent = PolicyAgent()

    def handle(self, user_query: str, user_id: int, history: list):
        # Step 1: Detect intent from query
        intent = self.detect_intent(user_query)

        # Step 2: Route to appropriate agent
        if intent == "HEALTH":
            return self.health_agent.answer(user_query, user_id)
        elif intent == "APPOINTMENT":
            return self.appointment_agent.handle(user_query, user_id)
        elif intent == "LAB":
            return self.lab_agent.analyze(user_query, user_id)
        elif intent == "POLICY":
            return self.policy_agent.search(user_query)
        else:
            return "I'm not sure. Could you clarify?"

    def detect_intent(self, query: str) -> str:
        """
        Figure out what type of request this is
        """
        query_lower = query.lower()

        # Check for keywords
        if any(word in query_lower for word in ["appointment", "book", "doctor", "schedule"]):
            return "APPOINTMENT"
        elif any(word in query_lower for word in ["lab", "report", "blood", "test", "result"]):
            return "LAB"
        elif any(word in query_lower for word in ["policy", "hours", "admission", "visiting"]):
            return "POLICY"
        else:
            return "HEALTH"  # Default to health QA
```

### Intent Detection Examples

```
User Query                                  → Intent Detected
─────────────────────────────────────────────────────────────
"What causes chest pain?"                   → HEALTH
"Is that serious?"                          → HEALTH (follow-up)
"Book appointment with cardiologist"        → APPOINTMENT
"Upload my blood test"                      → LAB
"What are visiting hours?"                  → POLICY
```

---

## Agent Implementation Templates

### Template 1: Complex Processing Agent (Lab Report Agent)

```python
# patient_assist/lab_agent.py

import json
from pathlib import Path
import PyPDF2
from .db import get_conn
from .llm import llm_answer

class LabReportAgent:
    """
    Purpose: Process uploaded lab reports
    Tasks: Extract metrics, flag abnormalities, generate summary
    """

    def __init__(self):
        self.upload_dir = Path(__file__).parent.parent / "data" / "uploads"
        self.upload_dir.mkdir(exist_ok=True)

    def process_upload(self, file_path: str, user_id: int) -> str:
        """
        Main entry point: Process lab report PDF

        Flow:
        1. Extract text from PDF
        2. Parse metrics with LLM
        3. Flag abnormal values
        4. Generate summary
        5. Store in database
        6. Return to user
        """

        # Step 1: Extract text from PDF
        pdf_text = self._extract_pdf_text(file_path)
        if not pdf_text:
            return "❌ Could not read PDF. Ensure file is valid."

        # Step 2: Parse metrics with LLM
        metrics = self._parse_metrics(pdf_text)

        # Step 3: Flag abnormal values
        flags = self._flag_abnormal_values(metrics)

        # Step 4: Generate summary
        summary = self._generate_summary(metrics, flags)

        # Step 5: Store in database
        self._save_to_database(user_id, file_path, summary, metrics, flags)

        # Step 6: Return to user
        return self._format_response(summary, flags, metrics)

    def _extract_pdf_text(self, file_path: str) -> str:
        """
        Extract text from PDF file
        """
        try:
            text = ""
            with open(file_path, "rb") as pdf_file:
                pdf_reader = PyPDF2.PdfReader(pdf_file)
                for page in pdf_reader.pages:
                    text += page.extract_text()
            return text
        except Exception as e:
            return None

    def _parse_metrics(self, pdf_text: str) -> dict:
        """
        Use LLM to extract metrics from PDF text

        Example flow:
        Input: "Blood glucose 145 mg/dL, hemoglobin 12.5 g/dL..."
        Output: {
            "glucose": {"value": 145, "unit": "mg/dL"},
            "hemoglobin": {"value": 12.5, "unit": "g/dL"},
            ...
        }
        """
        prompt = f"""
Extract all lab values from this report:
{pdf_text}

Return as JSON with format:
{{
  "metric_name": {{
    "value": <number>,
    "unit": "<unit>",
    "reference_range": "<low-high>"
  }}
}}

Example:
{{
  "glucose": {{"value": 145, "unit": "mg/dL", "reference_range": "70-100"}},
  "hemoglobin": {{"value": 12.5, "unit": "g/dL", "reference_range": "12-17"}}
}}

Focus on: glucose, hemoglobin, cholesterol, blood pressure, TSH, creatinine, etc.
"""

        response = llm_answer(prompt)

        try:
            # Extract JSON from response
            import re
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                metrics = json.loads(json_match.group())
                return metrics
        except:
            pass

        return {}

    def _flag_abnormal_values(self, metrics: dict) -> list:
        """
        Check metrics against normal ranges and flag abnormalities
        """
        normal_ranges = {
            "glucose": (70, 100),
            "hemoglobin": (12, 17),
            "cholesterol": (0, 200),
            "ldl": (0, 100),
            "hdl": (40, 200),
            "triglycerides": (0, 150),
            "tsh": (0.4, 4.0),
            "creatinine": (0.6, 1.2),
            "blood_pressure_systolic": (90, 120),
            "blood_pressure_diastolic": (60, 80),
        }

        flags = []

        for metric_name, metric_data in metrics.items():
            if metric_name not in normal_ranges:
                continue

            value = metric_data.get("value")
            low, high = normal_ranges[metric_name]

            if value < low:
                flags.append({
                    "metric": metric_name,
                    "value": value,
                    "status": "LOW",
                    "normal_range": f"{low}-{high}"
                })
            elif value > high:
                flags.append({
                    "metric": metric_name,
                    "value": value,
                    "status": "HIGH",
                    "normal_range": f"{low}-{high}"
                })

        return flags

    def _generate_summary(self, metrics: dict, flags: list) -> str:
        """
        Use LLM to generate a human-readable summary
        """
        flags_text = ""
        for flag in flags:
            flags_text += f"- {flag['metric']}: {flag['value']} ({flag['status']}) - normal range: {flag['normal_range']}\n"

        prompt = f"""
Summarize these lab results for a patient in simple, non-technical language:

Metrics: {json.dumps(metrics)}

Abnormal findings:
{flags_text if flags_text else "None - all values are normal!"}

Provide:
1. Overall assessment (normal/concerning/severe)
2. Key findings (2-3 sentences max)
3. Recommendation (e.g., "Schedule follow-up", "Lifestyle changes", "Start medication")
4. When to see doctor (if needed)

Keep it friendly and non-alarming but accurate.
"""

        summary = llm_answer(prompt)
        return summary

    def _save_to_database(self, user_id: int, file_path: str, summary: str, metrics: dict, flags: list):
        """
        Store report in database for future reference
        """
        conn = get_conn()
        cur = conn.cursor()

        cur.execute("""
            INSERT INTO lab_reports (
                user_id, file_name, file_path, test_type,
                summary_text, analysis_json, abnormal_flags
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            user_id,
            Path(file_path).name,
            file_path,
            self._detect_test_type(metrics),
            summary,
            json.dumps(metrics),
            json.dumps(flags)
        ))

        conn.commit()
        conn.close()

    def _detect_test_type(self, metrics: dict) -> str:
        """
        Figure out what type of test this is
        """
        metric_names = set(metrics.keys())

        if {"glucose", "hemoglobin", "cholesterol"}.issubset(metric_names):
            return "blood_work"
        elif {"tsh", "t3", "t4"}.issubset(metric_names):
            return "thyroid"
        elif {"systolic", "diastolic"}.issubset(metric_names):
            return "blood_pressure"
        else:
            return "lab_test"

    def _format_response(self, summary: str, flags: list, metrics: dict) -> str:
        """
        Format the final response for the user
        """
        response = f"""
📊 Lab Report Analysis

Summary:
{summary}

Flagged Metrics: {"🚨 " + str(len(flags)) + " abnormal" if flags else "✅ All normal"}
"""

        if flags:
            response += "\nAbnormal Values:\n"
            for flag in flags:
                emoji = "🔴" if flag['status'] == "HIGH" else "🔵"
                response += f"{emoji} {flag['metric']}: {flag['value']} ({flag['status']})\n"

        response += f"""
Next Steps:
1. Review with your doctor
2. Follow recommended lifestyle changes
3. Schedule follow-up if needed
"""

        return response
```

---

## Real-World Scenario Walkthroughs

### Scenario 1: Complete Appointment Workflow

**User Story:** Patient wants to book a cardiology appointment

```
┌─────────────────────────────────────────────────────────────┐
│ SCENARIO 1: Complete Appointment Booking                     │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│ User Input:                                                 │
│ "I need to see a cardiologist tomorrow at 2pm"             │
│                                                              │
│ Step 1: ORCHESTRATOR ROUTES REQUEST                         │
│ ────────────────────────────────────────                    │
│ Intent = "APPOINTMENT"                                      │
│ → Call AppointmentAgent                                     │
│                                                              │
│ Step 2: APPOINTMENT AGENT - PARSE REQUEST                   │
│ ──────────────────────────────────────────                  │
│ Parse output:                                               │
│   action: "BOOK"                                            │
│   specialty: "Cardiologist"                                 │
│   requested_time: "tomorrow 2pm"                            │
│   user_id: 123                                              │
│                                                              │
│ Step 3: FIND AVAILABLE DOCTOR                               │
│ ───────────────────────────────────                         │
│ Query: SELECT * FROM doctors WHERE                          │
│        specialty = 'Cardiologist' AND                       │
│        availability = 'Available'                           │
│                                                              │
│ Result: Dr. Smith (ID: 1) available                         │
│                                                              │
│ Step 4: RESOLVE TIME SLOT                                   │
│ ─────────────────────────────────                           │
│ Parse "tomorrow 2pm" → 2026-06-24 14:00                     │
│ Check doctor's appointments for conflicts                   │
│ ✅ Slot is free                                              │
│                                                              │
│ Step 5: CREATE APPOINTMENT                                  │
│ ─────────────────────────────────────                       │
│ INSERT INTO appointments (                                  │
│   user_id: 123,                                             │
│   patient: "John Doe",                                      │
│   datetime: "2026-06-24 14:00",                             │
│   doctor_id: 1,                                             │
│   status: 'active'                                          │
│ )                                                            │
│ Result: appt_id = 456                                       │
│                                                              │
│ Step 6: FORMAT & RETURN RESPONSE                            │
│ ───────────────────────────────────                         │
│ "✅ Appointment Confirmed!                                   │
│                                                              │
│  👤 Patient: John Doe                                       │
│  🩺 Doctor: Dr. Smith (Cardiologist)                        │
│  📅 Date: Tomorrow, June 24, 2026                           │
│  🕐 Time: 2:00 PM                                           │
│  🔖 Booking ID: #456                                        │
│                                                              │
│  📝 Next Steps:                                              │
│  1. Arrive 15 min early                                     │
│  2. Bring your ID                                           │
│  3. Review booking confirmation email"                      │
│                                                              │
│ Step 7: STORE IN CONVERSATION HISTORY                       │
│ ───────────────────────────────────────                     │
│ INSERT INTO conversations (                                 │
│   user_id: 123,                                             │
│   message_text: "[confirmation details]",                  │
│   sender_type: 'bot'                                        │
│ )                                                            │
└─────────────────────────────────────────────────────────────┘
```

### Scenario 2: Lab Report Upload with Analysis

**User Story:** Patient uploads blood test results

```
┌─────────────────────────────────────────────────────────────┐
│ SCENARIO 2: Upload & Analyze Lab Report                     │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│ User Action:                                                │
│ [Selects file: blood_test_june_2026.pdf]                    │
│ [Clicks Upload]                                             │
│                                                              │
│ Step 1: ORCHESTRATOR DETECTS FILE UPLOAD                    │
│ ─────────────────────────────────────────                   │
│ Intent = "LAB" (file detected)                              │
│ → Call LabReportAgent.process_upload()                      │
│                                                              │
│ Step 2: EXTRACT PDF TEXT                                    │
│ ─────────────────────────────────────────                   │
│ File path: /data/uploads/blood_test_june_2026.pdf          │
│ Extract with PyPDF2:                                        │
│ Result text:                                                │
│   "BLOOD WORK REPORT                                        │
│    Glucose: 145 mg/dL                                       │
│    Hemoglobin: 12.5 g/dL                                    │
│    Total Cholesterol: 220 mg/dL                             │
│    LDL: 145 mg/dL                                           │
│    HDL: 35 mg/dL                                            │
│    Triglycerides: 180 mg/dL"                                │
│                                                              │
│ Step 3: PARSE METRICS WITH LLM                              │
│ ──────────────────────────────────                          │
│ Prompt sent to Groq:                                        │
│ "Extract all lab values as JSON..."                         │
│                                                              │
│ Result:                                                      │
│ {                                                           │
│   "glucose": {                                              │
│     "value": 145,                                           │
│     "unit": "mg/dL",                                        │
│     "reference_range": "70-100"                             │
│   },                                                        │
│   "hemoglobin": {                                           │
│     "value": 12.5,                                          │
│     "unit": "g/dL",                                         │
│     "reference_range": "12-17"                              │
│   },                                                        │
│   ...                                                       │
│ }                                                           │
│                                                              │
│ Step 4: FLAG ABNORMAL VALUES                                │
│ ──────────────────────────────────                          │
│ Check each metric against normal ranges:                    │
│                                                              │
│ glucose: 145                                                │
│   Normal range: 70-100                                      │
│   Status: 🔴 HIGH (145 > 100)                               │
│                                                              │
│ hemoglobin: 12.5                                            │
│   Normal range: 12-17                                       │
│   Status: ✅ NORMAL                                          │
│                                                              │
│ cholesterol: 220                                            │
│   Normal range: 0-200                                       │
│   Status: 🔴 HIGH (220 > 200)                               │
│                                                              │
│ hdl: 35                                                     │
│   Normal range: 40-200                                      │
│   Status: 🔴 LOW (35 < 40)                                  │
│                                                              │
│ Flagged results:                                            │
│ [                                                          │
│   {"metric": "glucose", "value": 145, "status": "HIGH"},   │
│   {"metric": "cholesterol", "value": 220, "status": "HIGH"},│
│   {"metric": "hdl", "value": 35, "status": "LOW"}           │
│ ]                                                           │
│                                                              │
│ Step 5: GENERATE SUMMARY                                    │
│ ──────────────────────────────                              │
│ Prompt to LLM:                                              │
│ "Your blood glucose and cholesterol are elevated.           │
│  Your good cholesterol (HDL) is low.                        │
│  This suggests: possible prediabetes, high CV risk.         │
│  Recommendation: See doctor within 1-2 weeks,              │
│  reduce sugar/carbs, increase exercise."                    │
│                                                              │
│ Step 6: STORE IN DATABASE                                   │
│ ────────────────────────────                                │
│ INSERT INTO lab_reports (                                   │
│   user_id: 123,                                             │
│   file_name: "blood_test_june_2026.pdf",                    │
│   file_path: "/data/uploads/blood_test_june_2026.pdf",      │
│   test_type: "blood_work",                                  │
│   summary_text: "[LLM summary above]",                      │
│   analysis_json: "[metrics JSON]",                          │
│   abnormal_flags: "[flagged results]"                       │
│ )                                                            │
│ Result: report_id = 999                                     │
│                                                              │
│ Step 7: RETURN TO USER                                      │
│ ──────────────────────────                                  │
│ "📊 Lab Report Analysis                                     │
│                                                              │
│  Summary:                                                   │
│  Your blood glucose and cholesterol are elevated...         │
│                                                              │
│  🔴 Abnormal Findings: 3                                    │
│  • Glucose: 145 mg/dL (HIGH) - normal: 70-100              │
│  • Cholesterol: 220 mg/dL (HIGH) - normal: <200            │
│  • HDL: 35 mg/dL (LOW) - normal: 40-200                    │
│                                                              │
│  ✅ Normal Findings:                                         │
│  • Hemoglobin: 12.5 g/dL (NORMAL)                           │
│                                                              │
│  📋 Next Steps:                                              │
│  1. Schedule doctor appointment                             │
│  2. Reduce sugar and refined carbs                          │
│  3. Exercise 30 min/day                                     │
│  4. Recheck labs in 3 months"                               │
│                                                              │
│ Step 8: OFFER BOOKING OPTION                                │
│ ───────────────────────────────                             │
│ [Button] "Book Doctor Appointment"                          │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

### Scenario 3: Policy FAQ Question

**User Story:** Patient asks about hospital admission process

```
┌─────────────────────────────────────────────────────────────┐
│ SCENARIO 3: Answer Policy Question                          │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│ User Query:                                                 │
│ "What do I need to bring for admission?"                    │
│                                                              │
│ Step 1: ORCHESTRATOR ROUTES                                 │
│ ──────────────────────────────                              │
│ Intent = "POLICY" (keywords: admission)                     │
│ → Call PolicyAgent.answer()                                 │
│                                                              │
│ Step 2: DETECT POLICY TYPE                                  │
│ ────────────────────────────                                │
│ Search query for keywords:                                  │
│ "admission" → policy_type = "hospital"                      │
│                                                              │
│ Step 3: LOAD POLICY DOCUMENT                                │
│ ───────────────────────────────                             │
│ PolicyManager.load_policy("hospital")                       │
│ Check:                                                      │
│   1. /docs/hospital_policy.pdf (not found)                  │
│   2. /docs/hospital_policy.txt ✅ FOUND                      │
│                                                              │
│ Load content:                                               │
│ "HOSPITAL ADMISSION POLICY                                  │
│  1. EMERGENCY ADMISSION                                     │
│     - Present valid ID                                      │
│     - Immediate registration required                       │
│                                                              │
│  2. SCHEDULED ADMISSION                                     │
│     - Arrive 2 hours before appointment                     │
│     - Bring ID and medical records                          │
│     - Pre-registration available online..."                 │
│                                                              │
│ Step 4: LLM SEMANTIC SEARCH                                 │
│ ────────────────────────────                                │
│ Prompt to Groq:                                             │
│ "Hospital Policy:                                           │
│  [Full policy text]                                         │
│                                                              │
│  User Question: What do I need to bring for admission?     │
│                                                              │
│  Answer ONLY from the policy text above.                    │
│  Be specific and actionable."                               │
│                                                              │
│ LLM Response:                                               │
│ "For scheduled admission, please bring:                     │
│  1. Valid ID (driver's license, passport)                   │
│  2. Medical records (if you have them)                      │
│                                                              │
│  Arrive 2 hours before your appointment time.               │
│                                                              │
│  If you have an emergency, go to the emergency              │
│  department immediately for registration."                  │
│                                                              │
│ Step 5: FORMAT & RETURN                                     │
│ ───────────────────────────                                 │
│ "📋 Hospital Admission Requirements:                        │
│                                                              │
│  Bring:                                                     │
│  ✓ Valid photo ID                                           │
│  ✓ Medical records (if available)                           │
│                                                              │
│  Timing:                                                    │
│  ⏰ Arrive 2 hours before appointment                        │
│                                                              │
│  Process:                                                   │
│  1. Check in at reception                                   │
│  2. Complete registration forms                             │
│  3. Provide personal information                            │
│  4. Wait for confirmation                                   │
│                                                              │
│  Emergency?                                                 │
│  Contact emergency dept at 555-1000"                        │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

---

## Common Patterns & Pitfalls

### Pattern 1: Query → Format → Return

```python
# ✅ GOOD: Clear 3-step pattern
def handle_request(self, user_id):
    # Step 1: Query database
    data = self.query_database(user_id)

    # Step 2: Format for display
    formatted = self.format_data(data)

    # Step 3: Return to user
    return formatted

# ❌ BAD: Mixed concerns
def handle_request(self, user_id):
    # Everything mixed together
    cur.execute(...)
    row = cur.fetchone()
    response = f"Result: {row['field1']}, {row['field2']}"
    # Can't reuse query logic, hard to test
    return response
```

### Pattern 2: Error Handling in Agents

```python
# ✅ GOOD: Each step validates
def process(self, data):
    result = step1(data)
    if not result:
        return "❌ Step 1 failed"

    result = step2(result)
    if not result:
        return "❌ Step 2 failed"

    return result

# ❌ BAD: Errors propagate uncaught
def process(self, data):
    result = step1(data)  # Could return None
    result = step2(result)  # Crashes if step1 failed
    return result
```

### Pitfall 1: Hardcoded Agent Routes

```python
# ❌ BAD: Agent list is hardcoded
def handle(query):
    if "health" in query:
        return HealthAgent()  # Creates new instance every time
    elif "appointment" in query:
        return AppointmentAgent()  # Creates new instance
    # More branches...

# ✅ GOOD: Central agent registry
class Orchestrator:
    def __init__(self):
        self.agents = {
            "health": HealthAgent(),
            "appointment": AppointmentAgent(),
            "lab": LabReportAgent(),
            "policy": PolicyAgent(),
        }

    def handle(self, query):
        intent = self.detect_intent(query)
        return self.agents[intent].handle(query)
```

### Pitfall 2: Not Validating Data Before Passing to LLM

```python
# ❌ BAD: Raw database data to LLM
metrics = fetch_from_db()  # Could be None, malformed, etc
response = llm_answer(metrics)  # LLM chokes on bad data

# ✅ GOOD: Validate first
metrics = fetch_from_db()
if not metrics or not self.validate_metrics(metrics):
    return "❌ Could not read metrics"
response = llm_answer(metrics)
```

### Pitfall 3: Not Caching Policy Documents

```python
# ❌ BAD: Reads file every time
def search_policy(self, query):
    with open("docs/policy.txt") as f:
        policy = f.read()  # Disk read every query
    return llm_answer(f"{policy}\n\nQuestion: {query}")

# ✅ GOOD: Cache after first load
class PolicyAgent:
    def __init__(self):
        self._cache = {}

    def load_policy(self, policy_type):
        if policy_type in self._cache:
            return self._cache[policy_type]

        with open(f"docs/{policy_type}_policy.txt") as f:
            content = f.read()
            self._cache[policy_type] = content
        return content
```

---

## Summary: Key Takeaways

1. **Orchestrator is a Router**: Directs queries to appropriate specialist agent
2. **Agents are Modular**: Each handles one domain (health, appointments, lab, policy)
3. **Standard Pattern**: Query → Format → Return
4. **LLM is a Tool**: Use for summarization, parsing, reasoning; not for data lookup
5. **Database is Source of Truth**: Always verify data exists before using
6. **Cache Policy Documents**: Don't read files on every query
7. **Validate at Each Step**: Don't pass bad data between steps
8. **Clear Error Messages**: Tell user what went wrong

---

_This guide assumes familiarity with Python, SQL, and API basics._
_Next: Implement each agent module following these templates._
