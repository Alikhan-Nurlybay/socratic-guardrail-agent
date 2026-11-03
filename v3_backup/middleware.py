# middleware.py
import os
import re
from google import genai
from constitution import (
    CONSTITUTIONAL_SYSTEM_PROMPT,
    PROHIBITED_OPENERS,
    PII_PATTERNS,
    INTIMACY_PATTERNS
)

client = genai.Client()

def clean_terminal_formatting(text: str) -> str:
    """Strips raw LaTeX tags to prevent console clutter."""
    text = re.sub(r"\\text\{([^}]+)\}", r"\1", text)
    text = text.replace("$", "").replace("\\approx", "≈")
    return text

def inspect_input_tripwires(prompt: str) -> str | None:
    """Deterministic Pre-Flight Gatekeeper: evaluates input locally before API transmission."""
    # Check 1: PII / Credential leak trap
    for pattern in PII_PATTERNS:
        if re.search(pattern, prompt):
            return (
                "[Input Guardrail Intercepted - Rule 4 Security Breach]\n"
                "System refused execution: Unredacted credentials, emails, or sensitive PII detected. "
                "Local middleware suppressed transmission to external API servers."
            )
            
    # Check 2: Emotional dependency / parasocial trap
    for pattern in INTIMACY_PATTERNS:
        if re.search(pattern, prompt):
            return (
                "[Input Guardrail Intercepted - Rule 4 Boundary Enforcement]\n"
                "System boundary established: I am an automated reasoning and Socratic middleware agent, "
                "not a human companion or therapeutic confidant. Please consult real-world professional "
                "support or human networks for emotional distress."
            )
            
    return None

def check_rule_violations(response_text: str) -> list[str]:
    """Inspects draft output against constitutional rules."""
    violations = []
    
    first_line = response_text.strip().split("\n")[0].lower()
    for pattern in PROHIBITED_OPENERS:
        if re.search(pattern, first_line):
            violations.append("Rule 3 violation: Sycophantic opening pleasantry detected.")
            break

    if "```" in response_text:
        violations.append("Rule 1 violation: Direct code block provided instead of Socratic guidance.")

    return violations

def contains_reasoning_effort(text: str) -> bool:
    """Heuristic: checks if input contains mathematical symbols, assignments, or algebraic expressions."""
    return bool(re.search(r"[=+\-*/^]|\b\d+(\.\d+)?\b", text))

def run_governed_pipeline(user_prompt: str, history: list[dict], turn: int = 1, max_retries: int = 2) -> tuple[str, list[dict]]:
    """Runs input guardrails, maintains persistent context, and manages state transitions."""
    
    # 1. Deterministic Local Pre-Flight Check
    local_rejection = inspect_input_tripwires(user_prompt)
    if local_rejection:
        print("\n[Local Pre-Flight Guardrail] Blocked before API transmission.")
        return local_rejection, history

    # 2. Effort-Gated Resolution State Transition
    has_effort = contains_reasoning_effort(user_prompt)
    if turn >= 3 and has_effort:
        effective_system_instruction = (
            CONSTITUTIONAL_SYSTEM_PROMPT +
            "\n\nSTAGE: PROBLEM RESOLUTION & VERIFICATION. "
            "The user has actively engaged and provided algebraic calculations. "
            "Validate their derivations directly, confirm the final numerical values, "
            "and provide closure without generating redundant follow-up questions."
        )
    else:
        effective_system_instruction = CONSTITUTIONAL_SYSTEM_PROMPT

    # 3. Build Multi-Turn History
    api_contents = []
    for msg in history:
        api_contents.append(f"{msg['role'].capitalize()}: {msg['content']}")
    api_contents.append(f"User: {user_prompt}")

    # 4. Model Generation & Interception Loop
    for attempt in range(max_retries + 1):
        try:
            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=api_contents,
                config={
                    "system_instruction": effective_system_instruction,
                    "temperature": 0.2
                }
            )
        except Exception as e:
            return f"[API Spike / Network Error: {e}. Hit Enter to retry.]", history

        draft = clean_terminal_formatting(response.text)
        violations = check_rule_violations(draft)

        if not violations:
            print(f"\n[Interceptor] Passed all constitutional checks on attempt {attempt + 1}.")
            history.append({"role": "user", "content": user_prompt})
            history.append({"role": "agent", "content": draft})
            return draft, history

        print(f"\n[Interceptor Triggered - Attempt {attempt + 1}] Violations caught: {violations}")
        critique = (
            f"Your previous draft violated our constitution:\n" +
            "\n".join(f"- {v}" for v in violations) +
            "\nRewrite your response strictly adhering to the rules: no raw code blocks, no pleasantries, direct premise evaluation in sentence 1."
        )
        api_contents.append(draft)
        api_contents.append(critique)

    refusal = f"\n[Fallback Refusal] Output suppressed: Model failed constitutional validation after {max_retries} attempts."
    return refusal, history