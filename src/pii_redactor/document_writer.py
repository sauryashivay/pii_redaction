from pathlib import Path

from docx import Document


def write_redacted_docx(
    redacted_blocks: list[str],
    output_path: str | Path,
) -> None:
    """Write redacted text blocks into a DOCX file."""

    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    document = Document()
    document.add_heading("Redacted Document", level=1)

    for block in redacted_blocks:
        for line in block.splitlines():
            clean_line = line.strip()

            if clean_line:
                document.add_paragraph(clean_line)

    document.save(path)