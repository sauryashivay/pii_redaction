import argparse

from src.pii_redactor.detector import PiiDetector
from src.pii_redactor.document_utils import (
    extract_text,
    save_as_docx,
)
from src.pii_redactor.redactor import PiiRedactor


def main() -> None:
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--input",
        required=True,
    )

    parser.add_argument(
        "--output",
        required=True,
    )

    args = parser.parse_args()

    detector = PiiDetector()
    redactor = PiiRedactor()

    text_blocks = extract_text(args.input)
    redacted_blocks = []

    total_entities = 0

    for text in text_blocks:
        entities = detector.detect(text)
        total_entities += len(entities)

        redacted_blocks.append(
            redactor.redact(text, entities)
        )

    save_as_docx(
        redacted_blocks,
        args.output,
    )

    print("Redaction completed.")
    print(f"Detected entities: {total_entities}")
    print(f"Output saved to: {args.output}")


if __name__ == "__main__":
    main()