from collections import Counter
from pathlib import Path

from .detector import PiiDetector
from .document_reader import read_document
from .document_writer import write_redacted_docx
from .redactor import TextRedactor
from .replacement_generator import ReplacementGenerator


class RedactionPipeline:
    """Run the complete PII redaction workflow."""

    def __init__(self) -> None:
        self.detector = PiiDetector()
        self.generator = ReplacementGenerator()
        self.redactor = TextRedactor(self.generator)

    def process(
        self,
        input_path: str | Path,
        output_path: str | Path,
    ) -> dict[str, int]:
        blocks = read_document(input_path)

        redacted_blocks: list[str] = []
        detection_counts: Counter[str] = Counter()

        for block in blocks:
            entities = self.detector.detect(block.text)

            for entity in entities:
                detection_counts[entity.entity_type] += 1

            redacted_blocks.append(
                self.redactor.redact(
                    block.text,
                    entities,
                )
            )

        write_redacted_docx(
            redacted_blocks,
            output_path,
        )

        return dict(detection_counts)