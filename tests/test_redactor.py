from src.pii_redactor.detector import PiiDetector
from src.pii_redactor.redactor import PiiRedactor


def test_email_detection() -> None:
    detector = PiiDetector()

    result = detector.detect(
        "Email: student@example.com"
    )

    types = [
        entity["type"]
        for entity in result
    ]

    assert "EMAIL" in types


def test_phone_detection() -> None:
    detector = PiiDetector()

    result = detector.detect(
        "Phone: +91 98765 43210"
    )

    types = [
        entity["type"]
        for entity in result
    ]

    assert "PHONE" in types


def test_ticket_number_is_not_phone() -> None:
    detector = PiiDetector()

    result = detector.detect(
        "Ticket number 9876543210 is open."
    )

    types = [
        entity["type"]
        for entity in result
    ]

    assert "PHONE" not in types


def test_redaction_removes_email() -> None:
    detector = PiiDetector()
    redactor = PiiRedactor()

    text = "Email: student@example.com"
    entities = detector.detect(text)

    result = redactor.redact(
        text,
        entities,
    )

    assert "student@example.com" not in result


def test_repeated_values_are_consistent() -> None:
    redactor = PiiRedactor()

    first = redactor.get_replacement(
        "EMAIL",
        "student@example.com",
    )

    second = redactor.get_replacement(
        "EMAIL",
        "student@example.com",
    )

    assert first == second