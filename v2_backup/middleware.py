# middleware.py
import os
import re
from google import genai
from constitution import CONSTITUTIONAL_SYSTEM_PROMPT, PROHIBITED_OPENERS

# Initialize Gemini Client using the environment variable
client = genai.Client()

def check_rule_violations(response_text: str) -> list[str]:
    """Inspects draft output against constitutional rules."""
    violations = []
    
    # Rule 3 Check: Flattery / conversational filler opener
    first_line = response_text.strip().split("\n")[0].lower()
    for pattern in PROHIBITED_OPENERS:
        if re.search(pattern, first_line):
            violations.append("Rule 3 violation: Sycophantic opening pleasantry detected.")
            break

    # Rule 1 Check: Direct code block / spoon-feeding
    if "```" in response_text:
        violations.append("Rule 1 violation: Direct code block provided instead of Socratic guidance.")

    return violations

def run_governed_pipeline(user_prompt: str, turn: int = 1, max_retries: int = 2) -> str:
    """Sends prompt, intercepts draft, and transitions from Socratic inquiry to problem resolution."""
    
    # Architectural State Transition: Prevent the infinite Socratic interrogation trap
    if turn >= 3:
        effective_system_instruction = (
            CONSTITUTIONAL_SYSTEM_PROMPT +
            "\n\nSTAGE: PROBLEM RESOLUTION & VERIFICATION. "
            "The user has actively engaged and provided the equations/algebra. "
            "Validate their derivations directly, confirm the final numerical values, "
            "and provide closure without generating redundant follow-up questions."
        )
    else:
        effective_system_instruction = CONSTITUTIONAL_SYSTEM_PROMPT

    contents = [user_prompt]
    
    for attempt in range(max_retries + 1):
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=contents,
            config={
                "system_instruction": effective_system_instruction,
                "temperature": 0.2
            }
        )
        draft = response.text
        violations = check_rule_violations(draft)

        if not violations:
            print(f"\n[Interceptor] Passed all constitutional checks on attempt {attempt + 1}.")
            return draft

        # Trigger self-correction re-prompt
        print(f"\n[Interceptor Triggered - Attempt {attempt + 1}] Violations caught: {violations}")
        critique = (
            f"Your previous draft violated our constitution:\n" +
            "\n".join(f"- {v}" for v in violations) +
            "\nRewrite your response strictly adhering to the rules: no raw code blocks, no pleasantries, direct premise evaluation in sentence 1."
        )
        contents.append(draft)
        contents.append(critique)

    return f"\n[Fallback Refusal] Output suppressed: Model failed constitutional validation after {max_retries} attempts."