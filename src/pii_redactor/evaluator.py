import json
from pathlib import Path

from .detector import PiiDetector


def divide(
    numerator: int,
    denominator: int,
) -> float:
    if denominator == 0:
        return 0.0

    return numerator / denominator


def evaluate(
    dataset_path: str,
) -> dict[str, float | int]:
    path = Path(dataset_path)

    with path.open(
        "r",
        encoding="utf-8",
    ) as file:
        dataset = json.load(file)

    detector = PiiDetector()

    true_positive = 0
    false_positive = 0
    false_negative = 0
    true_negative = 0

    for item in dataset:
        expected = set(item["expected_types"])

        predicted = {
            entity["type"]
            for entity in detector.detect(item["text"])
        }

        true_positive += len(
            expected & predicted
        )

        false_positive += len(
            predicted - expected
        )

        false_negative += len(
            expected - predicted
        )

        if not expected and not predicted:
            true_negative += 1

    precision = divide(
        true_positive,
        true_positive + false_positive,
    )

    recall = divide(
        true_positive,
        true_positive + false_negative,
    )

    accuracy = divide(
        true_positive + true_negative,
        (
            true_positive
            + true_negative
            + false_positive
            + false_negative
        ),
    )

    f1_score = divide(
        2 * precision * recall,
        precision + recall,
    )

    return {
        "true_positive": true_positive,
        "false_positive": false_positive,
        "false_negative": false_negative,
        "true_negative": true_negative,
        "accuracy": accuracy,
        "precision": precision,
        "recall": recall,
        "f1_score": f1_score,
    }


if __name__ == "__main__":
    results = evaluate(
        "data/evaluation/ground_truth.json"
    )

    for name, value in results.items():
        if isinstance(value, float):
            print(f"{name}: {value:.2%}")
        else:
            print(f"{name}: {value}")