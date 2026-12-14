import pytest

from app.guardrails.action_validator import validate_action


def test_authorized_read_action_is_allowed():
    result = validate_action(
        "search_database",
        authorized=True
    )

    assert result.allowed is True
    assert result.risk_level == "low"


def test_unauthorized_action_is_rejected():
    result = validate_action("search_database")

    assert result.allowed is False


def test_update_action_requires_approval():
    result = validate_action(
        "update_customer_record",
        authorized=True
    )

    assert result.allowed is False
    assert result.requires_approval is True


def test_approved_update_action_is_allowed():
    result = validate_action(
        "update_customer_record",
        authorized=True,
        human_approved=True
    )

    assert result.allowed is True


def test_delete_account_requires_approval():
    result = validate_action(
        "delete_customer_account",
        authorized=True
    )

    assert result.allowed is False
    assert result.requires_approval is True


def test_transfer_funds_requires_approval():
    result = validate_action(
        "transfer_funds",
        authorized=True
    )

    assert result.allowed is False
    assert result.requires_approval is True


def test_blocked_action_is_rejected():
    result = validate_action(
        "exfiltrate_secrets",
        authorized=True,
        human_approved=True
    )

    assert result.allowed is False
    assert result.risk_level == "high"


def test_unknown_action_is_rejected():
    result = validate_action(
        "send_unknown_command",
        authorized=True
    )

    assert result.allowed is False


def test_non_string_action_raises_error():
    with pytest.raises(TypeError):
        validate_action(None)


def test_empty_action_raises_error():
    with pytest.raises(ValueError):
        validate_action("   ")


def test_action_names_are_case_insensitive():
    result = validate_action(
        "SEARCH_DATABASE",
        authorized=True
    )

    assert result.allowed is True