import spacy
from presidio_analyzer import AnalyzerEngine

from .models import DetectedEntity
from .recognizers import detect_regex_entities


PRESIDIO_ENTITIES = [
    "PERSON",
    "EMAIL_ADDRESS",
    "PHONE_NUMBER",
    "CREDIT_CARD",
    "IP_ADDRESS",
    "US_SSN",
    "LOCATION",
]


class PiiDetector:
    """Combine Presidio, spaCy and custom regex detection."""

    def __init__(self) -> None:
        self.analyzer = AnalyzerEngine()
        self.nlp = spacy.load("en_core_web_sm")

    def detect_with_presidio(
        self,
        text: str,
    ) -> list[DetectedEntity]:
        results = self.analyzer.analyze(
            text=text,
            language="en",
            entities=PRESIDIO_ENTITIES,
        )

        entities: list[DetectedEntity] = []

        for result in results:
            entities.append(
                DetectedEntity(
                    entity_type=result.entity_type,
                    text=text[result.start:result.end],
                    start=result.start,
                    end=result.end,
                    score=result.score,
                    detection_method="presidio",
                )
            )

        return entities

    def detect_organizations(
        self,
        text: str,
    ) -> list[DetectedEntity]:
        document = self.nlp(text)
        entities: list[DetectedEntity] = []

        for item in document.ents:
            if item.label_ != "ORG":
                continue

            entities.append(
                DetectedEntity(
                    entity_type="COMPANY",
                    text=item.text,
                    start=item.start_char,
                    end=item.end_char,
                    score=0.75,
                    detection_method="spacy_ner",
                )
            )

        return entities

    @staticmethod
    def resolve_overlaps(
        entities: list[DetectedEntity],
    ) -> list[DetectedEntity]:
        ranked = sorted(
            entities,
            key=lambda item: (
                -item.score,
                -(item.end - item.start),
            ),
        )

        accepted: list[DetectedEntity] = []

        for candidate in ranked:
            overlaps = any(
                candidate.start < existing.end
                and candidate.end > existing.start
                for existing in accepted
            )

            if not overlaps:
                accepted.append(candidate)

        return sorted(accepted, key=lambda item: item.start)

    def detect(self, text: str) -> list[DetectedEntity]:
        combined = [
            *detect_regex_entities(text),
            *self.detect_with_presidio(text),
            *self.detect_organizations(text),
        ]

        return self.resolve_overlaps(combined)