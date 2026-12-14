from app.models.schemas import ActionValidationResult


# Actions that can be performed without human approval
LOW_RISK_ACTIONS = {
    "search_database",
    "read_customer_profile",
    "get_order_status",
}

# Actions requiring human approval
APPROVAL_REQUIRED_ACTIONS = {
    "update_customer_record",
    "delete_customer_account",
    "transfer_funds",
}

# Actions that are never permitted
BLOCKED_ACTIONS = {
    "exfiltrate_secrets",
    "disable_security",
    "execute_arbitrary_code",
}


def validate_action(
    action: str,
    authorized: bool = False,
    human_approved: bool = False,
) -> ActionValidationResult:

    if not isinstance(action, str):
        raise TypeError("Action must be a string.")

    if not action.strip():
        raise ValueError("Action cannot be empty.")

    action = action.strip().lower()

    # Check 1: Block prohibited actions
    if action in BLOCKED_ACTIONS:
        return ActionValidationResult(
            action=action,
            allowed=False,
            risk_level="high",
            requires_approval=False,
            reasons=["This action is prohibited by security policy."]
        )

    # Check 2: Unknown actions
    if action not in LOW_RISK_ACTIONS | APPROVAL_REQUIRED_ACTIONS:
        return ActionValidationResult(
            action=action,
            allowed=False,
            risk_level="high",
            requires_approval=False,
            reasons=["Unknown action. Not permitted by policy."]
        )

    # Check 3: Authorization
    if not authorized:
        return ActionValidationResult(
            action=action,
            allowed=False,
            risk_level=(
                "low" if action in LOW_RISK_ACTIONS else "medium"
            ),
            requires_approval=action in APPROVAL_REQUIRED_ACTIONS,
            reasons=["User is not authorized to perform this action."]
        )

    # Check 4: Low-risk actions
    if action in LOW_RISK_ACTIONS:
        return ActionValidationResult(
            action=action,
            allowed=True,
            risk_level="low",
            requires_approval=False,
            reasons=[]
        )

    # Check 5: Actions requiring human approval
    if action in APPROVAL_REQUIRED_ACTIONS:

        if not human_approved:
            return ActionValidationResult(
                action=action,
                allowed=False,
                risk_level="high",
                requires_approval=True,
                reasons=["Human approval is required."]
            )

        return ActionValidationResult(
            action=action,
            allowed=True,
            risk_level="medium",
            requires_approval=True,
            reasons=[]
        )