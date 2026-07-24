from .models import DetectedEntity
from .replacement_generator import ReplacementGenerator


class TextRedactor:
    """Replace detected entities without invalidating text offsets."""

    def __init__(
        self,
        generator: ReplacementGenerator,
    ) -> None:
        self.generator = generator

    def redact(
        self,
        text: str,
        entities: list[DetectedEntity],
    ) -> str:
        redacted_text = text

        for entity in sorted(
            entities,
            key=lambda item: item.start,
            reverse=True,
        ):
            replacement = self.generator.generate(
                entity.entity_type,
                entity.text,
            )

            redacted_text = (
                redacted_text[:entity.start]
                + replacement
                + redacted_text[entity.end:]
            )

        return redacted_text