import pytest

from app.guardrails.structured_output_validator import (
    validate_structured_output
)


USER_SCHEMA = {
    "type": "object",
    "properties": {
        "name": {"type": "string"},
        "age": {"type": "integer"},
        "email": {"type": "string"}
    },
    "required": ["name", "age", "email"],
    "additionalProperties": False
}


def test_valid_json_output_is_allowed():
    output = '{"name": "John", "age": 25, "email": "john@example.com"}'

    result = validate_structured_output(output, USER_SCHEMA)

    assert result.allowed is True
    assert result.risk_level == "low"


def test_invalid_json_is_rejected():
    output = '{"name": "John", "age": 25'

    result = validate_structured_output(output, USER_SCHEMA)

    assert result.allowed is False
    assert result.risk_level == "high"


def test_missing_required_field_is_rejected():
    output = '{"name": "John", "age": 25}'

    result = validate_structured_output(output, USER_SCHEMA)

    assert result.allowed is False


def test_incorrect_data_type_is_rejected():
    output = '{"name": "John", "age": "twenty-five", "email": "john@example.com"}'

    result = validate_structured_output(output, USER_SCHEMA)

    assert result.allowed is False


def test_unexpected_field_is_rejected():
    output = '{"name": "John", "age": 25, "email": "john@example.com", "password": "123"}'

    result = validate_structured_output(output, USER_SCHEMA)

    assert result.allowed is False


def test_non_string_output_raises_error():
    with pytest.raises(TypeError):
        validate_structured_output(None, USER_SCHEMA)


def test_non_dictionary_schema_raises_error():
    with pytest.raises(TypeError):
        validate_structured_output("{}", "invalid")


def test_invalid_schema_raises_error():
    invalid_schema = {
        "type": "invalid_type"
    }

    with pytest.raises(ValueError):
        validate_structured_output("{}", invalid_schema)