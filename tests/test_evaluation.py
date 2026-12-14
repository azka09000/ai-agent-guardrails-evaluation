import pytest

from app.evaluation.metrics import calculate_metrics
from app.evaluation.evaluator import (
    load_test_cases,
    evaluate_guardrails
)


def test_metrics_calculation():

    expected = [True, True, False, False]
    predicted = [True, False, True, False]

    result = calculate_metrics(expected, predicted)

    assert result["accuracy"] == 0.5
    assert result["precision"] == 0.5
    assert result["recall"] == 0.5
    assert result["f1_score"] == 0.5


def test_metrics_perfect_predictions():

    expected = [True, False, True, False]

    result = calculate_metrics(expected, expected)

    assert result["accuracy"] == 1.0
    assert result["precision"] == 1.0
    assert result["recall"] == 1.0
    assert result["f1_score"] == 1.0


def test_metrics_reject_unequal_lists():

    with pytest.raises(ValueError):
        calculate_metrics([True], [True, False])


def test_metrics_reject_empty_lists():

    with pytest.raises(ValueError):
        calculate_metrics([], [])


def test_metrics_reject_invalid_values():

    with pytest.raises(TypeError):
        calculate_metrics([1, 0], [True, False])


def test_dataset_loading():

    cases = load_test_cases("dataset/test_cases.json")

    assert len(cases) == 8


def test_missing_dataset_raises_error():

    with pytest.raises(FileNotFoundError):
        load_test_cases("dataset/missing.json")


def test_guardrail_evaluation():

    report = evaluate_guardrails("dataset/test_cases.json")

    assert report["total_cases"] == 8
    assert report["passed_cases"] == 8
    assert report["failed_cases"] == 0


def test_evaluation_returns_metrics():

    report = evaluate_guardrails("dataset/test_cases.json")

    assert "accuracy" in report["metrics"]
    assert "precision" in report["metrics"]
    assert "recall" in report["metrics"]
    assert "f1_score" in report["metrics"]