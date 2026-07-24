from pathlib import Path

import pymupdf
from docx import Document


def extract_text(file_path: str | Path) -> list[str]:
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(
            f"Input file does not exist: {path}"
        )

    if path.suffix.lower() == ".pdf":
        return extract_pdf_text(path)

    if path.suffix.lower() == ".docx":
        return extract_docx_text(path)

    raise ValueError("Only PDF and DOCX files are supported.")


def extract_pdf_text(path: Path) -> list[str]:
    document = pymupdf.open(path)
    blocks = []

    for page in document:
        text = page.get_text("text", sort=True)

        if text.strip():
            blocks.append(text)

    document.close()
    return blocks


def extract_docx_text(path: Path) -> list[str]:
    document = Document(path)
    blocks = []

    for paragraph in document.paragraphs:
        if paragraph.text.strip():
            blocks.append(paragraph.text)

    for table in document.tables:
        for row in table.rows:
            for cell in row.cells:
                for paragraph in cell.paragraphs:
                    if paragraph.text.strip():
                        blocks.append(paragraph.text)

    return blocks


def save_as_docx(
    blocks: list[str],
    output_path: str | Path,
) -> None:
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)

    document = Document()
    document.add_heading("Redacted Document", level=1)

    for block in blocks:
        for line in block.splitlines():
            if line.strip():
                document.add_paragraph(line.strip())

    document.save(output)