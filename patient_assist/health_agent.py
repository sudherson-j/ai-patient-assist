"""Health QA Agent - Provides medical Q&A with safety disclaimers."""
from .knowledge import answer_general, SYMPTOMS, DOCTORS
from .llm import llm_answer


class HealthQAAgent:
    """
    Answers health and medical questions using knowledge base + LLM fallback.
    Includes safety disclaimers and doctor recommendations.
    """

    def __init__(self):
        self.symptoms = SYMPTOMS
        self.doctors = DOCTORS

    def get_relevant_doctor(self, query: str) -> str:
        """Find relevant doctor specialty based on query."""
        query_lower = query.lower()

        for symptom, specialty in self.symptoms.items():
            if symptom in query_lower:
                # Find doctor with this specialty
                for doctor in self.doctors:
                    if doctor["specialty"] == specialty and doctor["availability"] == "Available":
                        return f"{doctor['name']} ({specialty})"
                return specialty

        return None

    def handle(self, query: str, user_id: int = None) -> str:
        """
        Main entry point for health Q&A.
        """
        # Check if user is asking about a specific symptom
        relevant_doctor = self.get_relevant_doctor(query)

        # Get answer from knowledge base first
        answer = answer_general(query)

        # Build response with safety disclaimer
        response = f"""
⚕️ Health Information

{answer}

⚠️ Important Disclaimer:
This information is for educational purposes only and should NOT replace professional medical advice. 
If you experience severe symptoms, call 911 or visit the emergency department immediately.

For persistent symptoms, please consult with a healthcare provider.
"""

        # Add doctor recommendation if relevant
        if relevant_doctor:
            response += f"\n🏥 Recommended Specialist: {relevant_doctor}"
            response += f"\nWould you like to book an appointment?"

        return response

    def ask_llm(self, query: str) -> str:
        """
        Use LLM for more complex health questions not in knowledge base.
        """
        prompt = f"""
You are a helpful health information assistant. Provide accurate, evidence-based health information.
ALWAYS include appropriate medical disclaimers.

User Question: {query}

Provide:
1. Brief, accurate answer
2. When to seek emergency care
3. When to consult a doctor
4. Any relevant lifestyle recommendations

Keep response concise (150-200 words).
"""

        try:
            response = llm_answer(prompt)
            return f"""
ℹ️ Health Information

{response}

⚠️ Disclaimer: This is educational information only. Please consult healthcare providers for diagnosis and treatment.
"""
        except Exception as e:
            return f"Unable to provide information at this time: {str(e)}"

    def search_symptoms(self, symptoms: list) -> str:
        """
        Search for conditions and specialists based on multiple symptoms.
        """
        if not symptoms:
            return "Please describe your symptoms."

        relevant_doctors = set()
        for symptom in symptoms:
            symptom_lower = symptom.lower()
            for key, specialty in self.symptoms.items():
                if key in symptom_lower:
                    relevant_doctors.add(specialty)

        if not relevant_doctors:
            return f"Could not find relevant specialists for: {', '.join(symptoms)}. Please consult a General Practitioner."

        # Get available doctors for these specialties
        available = [
            d for d in self.doctors
            if d["specialty"] in relevant_doctors and d["availability"] == "Available"
        ]

        if not available:
            return f"Relevant specialties: {', '.join(relevant_doctors)}. Unfortunately, specialists are currently unavailable."

        response = f"""
🏥 Recommended Specialists for: {', '.join(symptoms)}

Available doctors:
"""
        for doctor in available[:5]:  # Limit to 5
            response += f"\n• {doctor['name']} - {doctor['specialty']}"

        response += "\n\nWould you like to book an appointment with any of these doctors?"
        return response
