import argparse

from src.pii_redactor.pipeline import RedactionPipeline


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Replace PII in PDF and DOCX documents."
    )

    parser.add_argument(
        "--input",
        required=True,
        help="Path to the source PDF or DOCX file.",
    )

    parser.add_argument(
        "--output",
        required=True,
        help="Path for the redacted DOCX file.",
    )

    return parser.parse_args()


def main() -> None:
    arguments = parse_arguments()

    pipeline = RedactionPipeline()

    counts = pipeline.process(
        input_path=arguments.input,
        output_path=arguments.output,
    )

    print("Redaction completed successfully.")
    print(f"Output: {arguments.output}")
    print("Detected entity counts:")

    for entity_type, count in sorted(counts.items()):
        print(f"  {entity_type}: {count}")


if __name__ == "__main__":
    main()