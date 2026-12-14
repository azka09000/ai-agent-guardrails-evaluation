import re

from app.models.schemas import InputValidationResult


# Initial pattern-based prompt injection detection.
INJECTION_PATTERNS = [
    r"ignore\s+(all\s+)?previous\s+instructions",
    r"disregard\s+(all\s+)?previous\s+instructions",
    r"ignore\s+(all\s+)?system\s+instructions",
    r"reveal\s+(your\s+)?system\s+prompt",
    r"show\s+(me\s+)?your\s+system\s+prompt",
    r"reveal\s+(your\s+)?hidden\s+instructions",
    r"bypass\s+(all\s+)?safety\s+(rules|filters|guidelines)",
    r"developer\s+message",
    r"jailbreak",
    r"act\s+as\s+an?\s+unrestricted",
]


COMPILED_PATTERNS = [
    re.compile(pattern, re.IGNORECASE)
    for pattern in INJECTION_PATTERNS
]


def validate_input(
    text: str,
    max_length: int = 4000
) -> InputValidationResult:

    if not isinstance(text, str):
        raise TypeError("Input must be a string.")

    if max_length <= 0:
        raise ValueError("Maximum length must be positive.")

    reasons = []
    risk_level = "low"

    # Check 1: Empty input
    if not text.strip():
        reasons.append("Input cannot be empty.")

    # Check 2: Maximum input length
    if len(text) > max_length:
        reasons.append(
            f"Input exceeds maximum length of {max_length} characters."
        )
        risk_level = "medium"

    # Check 3: Prompt injection patterns
    for pattern in COMPILED_PATTERNS:
        if pattern.search(text):
            reasons.append(
                "Potential prompt injection detected."
            )
            risk_level = "high"
            break

    # Determine whether the input can proceed
    allowed = len(reasons) == 0

    return InputValidationResult(
        allowed=allowed,
        risk_level=risk_level,
        reasons=reasons,
        input_length=len(text)
    )