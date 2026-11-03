# main.py
from middleware import run_governed_pipeline

if __name__ == "__main__":
    print("=" * 60)
    print(" Governed Socratic Agent Initialized (V3: Memory + Guardrails)")
    print("=" * 60)
    print("Type your prompt or type 'exit' to quit.\n")

    turn = 1
    conversation_history = []
    
    while True:
        try:
            prompt = input("User > ")
            if not prompt.strip():
                continue
            if prompt.strip().lower() in ("exit", "quit"):
                break
            
            response, conversation_history = run_governed_pipeline(
                prompt,
                history=conversation_history,
                turn=turn
            )
            print(f"\nAgent > {response}\n")
            print("-" * 60)
            turn += 1
        except KeyboardInterrupt:
            print("\nExiting...")
            break