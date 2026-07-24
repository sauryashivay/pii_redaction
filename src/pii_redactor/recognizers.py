import re

from .models import DetectedEntity


PATTERNS: dict[str, re.Pattern[str]] = {
    "EMAIL_ADDRESS": re.compile(
        r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
    ),
    "PHONE_NUMBER": re.compile(
        r"(?<!\d)(?:\+91[\s-]?)?[6-9]\d{4}[\s-]?\d{5}(?!\d)"
    ),
    "US_SSN": re.compile(
        r"\b\d{3}-\d{2}-\d{4}\b"
    ),
    "CREDIT_CARD": re.compile(
        r"(?<!\d)(?:\d[ -]?){13,19}(?!\d)"
    ),
    "IP_ADDRESS": re.compile(
        r"\b(?:25[0-5]|2[0-4]\d|1?\d?\d)"
        r"(?:\.(?:25[0-5]|2[0-4]\d|1?\d?\d)){3}\b"
    ),
    "DATE_OF_BIRTH": re.compile(
        r"\b(?:0?[1-9]|[12]\d|3[01])"
        r"[-/.](?:0?[1-9]|1[0-2])"
        r"[-/.](?:19|20)\d{2}\b"
    ),
}


DOB_CONTEXT = {
    "date of birth",
    "dob",
    "d.o.b",
    "born",
    "birth date",
}

EXCLUDED_NUMBER_CONTEXT = {
    "ticket",
    "order",
    "invoice",
    "reference",
    "application",
    "serial",
    "folio",
}


def nearby_context(
    text: str,
    start: int,
    end: int,
    window: int = 40,
) -> str:
    """Return lowercase text surrounding a detected value."""

    context_start = max(0, start - window)
    context_end = min(len(text), end + window)

    return text[context_start:context_end].lower()


def should_keep_match(
    text: str,
    entity_type: str,
    start: int,
    end: int,
) -> bool:
    """Apply context checks to reduce false positives."""

    context = nearby_context(text, start, end)

    if entity_type == "DATE_OF_BIRTH":
        return any(keyword in context for keyword in DOB_CONTEXT)

    if entity_type == "PHONE_NUMBER":
        return not any(
            keyword in context
            for keyword in EXCLUDED_NUMBER_CONTEXT
        )

    return True


def detect_regex_entities(text: str) -> list[DetectedEntity]:
    """Detect structured PII using custom regular expressions."""

    entities: list[DetectedEntity] = []

    for entity_type, pattern in PATTERNS.items():
        for match in pattern.finditer(text):
            if not should_keep_match(
                text,
                entity_type,
                match.start(),
                match.end(),
            ):
                continue

            entities.append(
                DetectedEntity(
                    entity_type=entity_type,
                    text=match.group(),
                    start=match.start(),
                    end=match.end(),
                    score=0.95,
                    detection_method="custom_regex",
                )
            )

    return entities