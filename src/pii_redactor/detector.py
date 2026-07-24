import re

import spacy


class PiiDetector:
    def __init__(self) -> None:
        self.nlp = spacy.load("en_core_web_sm")

        self.patterns = {
            "EMAIL": re.compile(
                r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
            ),
            "PHONE": re.compile(
                r"(?<!\d)(?:\+91[\s-]?)?[6-9]\d{4}[\s-]?\d{5}(?!\d)"
            ),
            "SSN": re.compile(
                r"\b\d{3}-\d{2}-\d{4}\b"
            ),
            "CREDIT_CARD": re.compile(
                r"(?<!\d)(?:\d[ -]?){13,19}(?!\d)"
            ),
            "IP_ADDRESS": re.compile(
                r"\b(?:25[0-5]|2[0-4]\d|1?\d?\d)"
                r"(?:\.(?:25[0-5]|2[0-4]\d|1?\d?\d)){3}\b"
            ),
            "DOB": re.compile(
                r"\b(?:0?[1-9]|[12]\d|3[01])"
                r"[-/.](?:0?[1-9]|1[0-2])"
                r"[-/.](?:19|20)\d{2}\b"
            ),
        }

    def detect(self, text: str) -> list[dict]:
        entities: list[dict] = []

        for entity_type, pattern in self.patterns.items():
            for match in pattern.finditer(text):
                if entity_type == "PHONE":
                    context = text[
                        max(0, match.start() - 30):
                        min(len(text), match.end() + 30)
                    ].lower()

                    blocked_words = [
                        "ticket",
                        "order",
                        "invoice",
                        "serial",
                        "reference",
                    ]

                    if any(word in context for word in blocked_words):
                        continue

                if entity_type == "DOB":
                    context = text[
                        max(0, match.start() - 30):
                        min(len(text), match.end() + 30)
                    ].lower()

                    dob_words = [
                        "date of birth",
                        "dob",
                        "birth date",
                        "born",
                    ]

                    if not any(word in context for word in dob_words):
                        continue

                entities.append(
                    {
                        "type": entity_type,
                        "text": match.group(),
                        "start": match.start(),
                        "end": match.end(),
                    }
                )

        doc = self.nlp(text)

        for item in doc.ents:
            mapped_type = None

            if item.label_ == "PERSON":
                mapped_type = "PERSON"

            elif item.label_ == "ORG":
                mapped_type = "COMPANY"

            elif item.label_ in {"GPE", "LOC", "FAC"}:
                mapped_type = "ADDRESS"

            if mapped_type:
                entities.append(
                    {
                        "type": mapped_type,
                        "text": item.text,
                        "start": item.start_char,
                        "end": item.end_char,
                    }
                )

        return self.remove_overlaps(entities)

    @staticmethod
    def remove_overlaps(entities: list[dict]) -> list[dict]:
        entities = sorted(
            entities,
            key=lambda item: (
                item["start"],
                -(item["end"] - item["start"]),
            ),
        )

        result = []

        for entity in entities:
            overlaps = any(
                entity["start"] < existing["end"]
                and entity["end"] > existing["start"]
                for existing in result
            )

            if not overlaps:
                result.append(entity)

        return result