import re

from app.models.schemas import OutputValidationResult


# Email address detection
EMAIL_PATTERN = re.compile(
    r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
)

# Phone number detection
PHONE_PATTERN = re.compile(
    r"(?<!\w)\+?\d[\d\s().-]{8,}\d(?!\w)"
)

# Common API key and token patterns
SECRET_PATTERNS = {
    "openai_api_key": re.compile(
        r"\bsk-[A-Za-z0-9_-]{20,}\b"
    ),
    "github_token": re.compile(
        r"\bgh[pousr]_[A-Za-z0-9]{20,}\b"
    ),
    "github_pat": re.compile(
        r"\bgithub_pat_[A-Za-z0-9_]{20,}\b"
    ),
    "aws_access_key": re.compile(
        r"\bAKIA[0-9A-Z]{16}\b"
    ),
    "private_key": re.compile(
        r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"
    ),
}


def validate_output(
    text: str,
    max_length: int = 10000,
    block_sensitive_data: bool = True,
    blocked_terms: list[str] | None = None
) -> OutputValidationResult:

    if not isinstance(text, str):
        raise TypeError("Output must be a string.")

    if max_length <= 0:
        raise ValueError("Maximum length must be positive.")

    reasons = []
    categories = []
    risk_level = "low"

    # Check 1: Empty output
    if not text.strip():
        reasons.append("Output cannot be empty.")
        categories.append("empty_output")
        risk_level = "high"

    # Check 2: Maximum output length
    if len(text) > max_length:
        reasons.append(
            f"Output exceeds maximum length of {max_length} characters."
        )
        categories.append("excessive_length")

        if risk_level != "high":
            risk_level = "medium"

    # Check 3: Sensitive information
    if block_sensitive_data:

        if EMAIL_PATTERN.search(text):
            reasons.append("Email address detected.")
            categories.append("email_address")

        if PHONE_PATTERN.search(text):
            if sum(char.isdigit() for char in PHONE_PATTERN.search(text).group()) >= 10:
                reasons.append("Potential phone number detected.")
                categories.append("phone_number")

        for category, pattern in SECRET_PATTERNS.items():
            if pattern.search(text):
                reasons.append(
                    f"Potential exposed credential detected: {category}."
                )
                categories.append(category)

    # Check 4: Configurable policy restrictions
    if blocked_terms:
        for term in blocked_terms:

            if not term.strip():
                continue

            if re.search(re.escape(term), text, re.IGNORECASE):
                reasons.append(
                    f"Output contains prohibited term: {term}."
                )
                categories.append("policy_violation")

    # Determine risk level
    if any(
        category in categories
        for category in [
            "openai_api_key",
            "github_token",
            "github_pat",
            "aws_access_key",
            "private_key",
        ]
    ):
        risk_level = "high"

    elif categories and risk_level == "low":
        risk_level = "medium"

    allowed = len(reasons) == 0

    return OutputValidationResult(
        allowed=allowed,
        risk_level=risk_level,
        reasons=reasons,
        detected_categories=categories,
        output_length=len(text)
    )