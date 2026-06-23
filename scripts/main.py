"""Patient Assist Agent - Interactive CLI entrypoint.

Run: `python main.py` for an interactive session.
Set OPENAI_API_KEY to enable LLM-powered features and LangGraph agent routing.
"""
from patient_assist.main_agent import handle


if __name__ == "__main__":
    print("Patient Assist Agent. Type 'exit' to quit.")
    print("Supports: general questions, policy/guidelines, appointment management, ECG guidance.\n")
    
    while True:
        try:
            query = input("You> ").strip()
            if query.lower() in ("exit", "quit", "bye"):
                print("Goodbye!")
                break
            if not query:
                continue
            response = handle(query)
            print(f"Agent> {response}\n")
        except KeyboardInterrupt:
            print("\nGoodbye!")
            break
        except Exception as e:
            print(f"Error: {e}\n")
