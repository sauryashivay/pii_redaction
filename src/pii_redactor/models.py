from dataclasses import dataclass


@dataclass(frozen=True)
class TextBlock:
    """Represents one extracted unit of document text."""

    text: str
    source_type: str
    source_index: int


@dataclass(frozen=True)
class DetectedEntity:
    """Represents one detected PII entity."""

    entity_type: str
    text: str
    start: int
    end: int
    score: float
    detection_method: str