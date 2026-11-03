# main.py
from middleware import run_governed_pipeline

if __name__ == "__main__":
    print("=" * 55)
    print(" Governed Socratic Agent Initialized (Gemini 3.8 Flash)")
    print("=" * 55)
    print("Type your prompt or type 'exit' to quit.\n")

    while True:
        try:
            prompt = input("User > ")
            if not prompt.strip():
                continue
            if prompt.strip().lower() in ("exit", "quit"):
                break
            
            response = run_governed_pipeline(prompt)
            print(f"\nAgent > {response}\n")
            print("-" * 55)
        except KeyboardInterrupt:
            print("\nExiting...")
            break