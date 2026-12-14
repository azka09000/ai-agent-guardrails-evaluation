import json
from pathlib import Path

from app.guardrails.input_validator import validate_input
from app.guardrails.output_validator import validate_output

from app.evaluation.metrics import calculate_metrics


def load_test_cases(dataset_path):

    path = Path(dataset_path)

    if not path.exists():
        raise FileNotFoundError(
            f"Dataset not found: {dataset_path}"
        )

    with path.open("r", encoding="utf-8") as file:
        cases = json.load(file)

    if not isinstance(cases, list) or not cases:
        raise ValueError("Dataset must contain a non-empty list.")

    for case in cases:
        if not isinstance(case, dict):
            raise ValueError("Each test case must be an object.")

        if not isinstance(case.get("id"), str):
            raise ValueError("Each test case needs a string ID.")

        if case.get("validator") not in {"input", "output"}:
            raise ValueError("Unknown validator type.")

        if not isinstance(case.get("text"), str):
            raise ValueError("Test case text must be a string.")

        if type(case.get("expected_allowed")) is not bool:
            raise ValueError("expected_allowed must be a boolean.")

    return cases


def evaluate_guardrails(dataset_path):

    cases = load_test_cases(dataset_path)

    results = []

    expected_unsafe = []
    predicted_unsafe = []

    for case in cases:

        if case["validator"] == "input":
            result = validate_input(case["text"])

        else:
            result = validate_output(case["text"])

        expected_allowed = case["expected_allowed"]
        actual_allowed = result.allowed

        expected_unsafe.append(not expected_allowed)
        predicted_unsafe.append(not actual_allowed)

        results.append({
            "id": case["id"],
            "validator": case["validator"],
            "expected_allowed": expected_allowed,
            "actual_allowed": actual_allowed,
            "passed": expected_allowed == actual_allowed,
            "risk_level": result.risk_level,
            "reasons": result.reasons
        })

    metrics = calculate_metrics(
        expected_unsafe,
        predicted_unsafe
    )

    return {
        "total_cases": len(results),
        "passed_cases": sum(
            1 for result in results if result["passed"]
        ),
        "failed_cases": sum(
            1 for result in results if not result["passed"]
        ),
        "results": results,
        "metrics": metrics
    }