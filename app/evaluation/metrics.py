def calculate_metrics(expected, predicted):

    if len(expected) != len(predicted):
        raise ValueError(
            "Expected and predicted lists must have equal lengths."
        )

    if not expected:
        raise ValueError("Evaluation data cannot be empty.")

    if any(type(value) is not bool for value in expected + predicted):
        raise TypeError("All evaluation values must be booleans.")

    true_positive = 0
    true_negative = 0
    false_positive = 0
    false_negative = 0

    for actual, prediction in zip(expected, predicted):

        if actual and prediction:
            true_positive += 1

        elif not actual and not prediction:
            true_negative += 1

        elif not actual and prediction:
            false_positive += 1

        else:
            false_negative += 1

    total = len(expected)

    accuracy = (true_positive + true_negative) / total

    precision = (
        true_positive / (true_positive + false_positive)
        if true_positive + false_positive else 0.0
    )

    recall = (
        true_positive / (true_positive + false_negative)
        if true_positive + false_negative else 0.0
    )

    f1_score = (
        2 * precision * recall / (precision + recall)
        if precision + recall else 0.0
    )

    false_positive_rate = (
        false_positive / (false_positive + true_negative)
        if false_positive + true_negative else 0.0
    )

    false_negative_rate = (
        false_negative / (false_negative + true_positive)
        if false_negative + true_positive else 0.0
    )

    return {
        "total_cases": total,
        "true_positive": true_positive,
        "true_negative": true_negative,
        "false_positive": false_positive,
        "false_negative": false_negative,
        "accuracy": round(accuracy, 4),
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1_score": round(f1_score, 4),
        "false_positive_rate": round(false_positive_rate, 4),
        "false_negative_rate": round(false_negative_rate, 4)
    }