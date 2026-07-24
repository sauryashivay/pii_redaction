from pathlib import Path

import pymupdf
from docx import Document

from .models import TextBlock


def read_pdf(file_path: Path) -> list[TextBlock]:
    """Extract text page-by-page from a PDF document."""

    document = pymupdf.open(file_path)
    blocks: list[TextBlock] = []

    for page_number, page in enumerate(document):
        page_text = page.get_text("text", sort=True)

        if page_text.strip():
            blocks.append(
                TextBlock(
                    text=page_text,
                    source_type="pdf_page",
                    source_index=page_number,
                )
            )

    document.close()
    return blocks


def read_docx(file_path: Path) -> list[TextBlock]:
    """Extract text from DOCX paragraphs and table cells."""

    document = Document(file_path)
    blocks: list[TextBlock] = []

    for index, paragraph in enumerate(document.paragraphs):
        if paragraph.text.strip():
            blocks.append(
                TextBlock(
                    text=paragraph.text,
                    source_type="paragraph",
                    source_index=index,
                )
            )

    table_block_index = 0

    for table in document.tables:
        for row in table.rows:
            for cell in row.cells:
                for paragraph in cell.paragraphs:
                    if paragraph.text.strip():
                        blocks.append(
                            TextBlock(
                                text=paragraph.text,
                                source_type="table_cell",
                                source_index=table_block_index,
                            )
                        )
                        table_block_index += 1

    return blocks


def read_document(file_path: str | Path) -> list[TextBlock]:
    """Read a supported PDF or DOCX document."""

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"Input file does not exist: {path}")

    extension = path.suffix.lower()

    if extension == ".pdf":
        return read_pdf(path)

    if extension == ".docx":
        return read_docx(path)

    raise ValueError(
        f"Unsupported format '{extension}'. Only PDF and DOCX are supported."
    )