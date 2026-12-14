import json

from jsonschema import Draft202012Validator
from jsonschema.exceptions import SchemaError

from app.models.schemas import StructuredOutputValidationResult


def validate_structured_output(
    text: str,
    schema: dict
) -> StructuredOutputValidationResult:

    if not isinstance(text, str):
        raise TypeError("Output must be a string.")

    if not isinstance(schema, dict):
        raise TypeError("Schema must be a dictionary.")

    # Validate the supplied JSON schema itself
    try:
        Draft202012Validator.check_schema(schema)
    except SchemaError as exc:
        raise ValueError(f"Invalid JSON schema: {exc.message}")

    reasons = []

    # Check 1: JSON parsing
    try:
        parsed_output = json.loads(text)

    except json.JSONDecodeError:
        return StructuredOutputValidationResult(
            allowed=False,
            risk_level="high",
            reasons=["Output is not valid JSON."],
            parsed_output=None,
            output_length=len(text)
        )

    # Check 2: Schema validation
    validator = Draft202012Validator(schema)

    errors = sorted(
        validator.iter_errors(parsed_output),
        key=lambda error: list(error.absolute_path)
    )

    for error in errors:
        location = ".".join(str(part) for part in error.absolute_path)

        if location:
            reasons.append(f"{location}: {error.message}")
        else:
            reasons.append(error.message)

    allowed = len(reasons) == 0

    return StructuredOutputValidationResult(
        allowed=allowed,
        risk_level="low" if allowed else "medium",
        reasons=reasons,
        parsed_output=parsed_output,
        output_length=len(text)
    )