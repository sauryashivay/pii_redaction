import tempfile
from pathlib import Path

import streamlit as st

from src.pii_redactor.detector import PiiDetector
from src.pii_redactor.document_utils import (
    extract_text,
    save_as_docx,
)
from src.pii_redactor.redactor import PiiRedactor


st.set_page_config(
    page_title="PII Redaction Tool",
    page_icon="🔐",
)

st.title("PII Redaction Tool")

st.write(
    "Upload a PDF or DOCX document. "
    "Detected PII will be replaced with synthetic values."
)

uploaded_file = st.file_uploader(
    "Choose a document",
    type=["pdf", "docx"],
)

if uploaded_file is not None:
    if st.button("Redact document"):
        try:
            with st.spinner("Processing document..."):
                with tempfile.TemporaryDirectory() as temp_dir:
                    temp_dir_path = Path(temp_dir)

                    input_path = (
                        temp_dir_path / uploaded_file.name
                    )

                    output_path = (
                        temp_dir_path / "redacted_document.docx"
                    )

                    input_path.write_bytes(
                        uploaded_file.getvalue()
                    )

                    detector = PiiDetector()
                    redactor = PiiRedactor()

                    text_blocks = extract_text(input_path)
                    redacted_blocks = []

                    counts: dict[str, int] = {}

                    for text in text_blocks:
                        entities = detector.detect(text)

                        for entity in entities:
                            entity_type = entity["type"]

                            counts[entity_type] = (
                                counts.get(entity_type, 0) + 1
                            )

                        redacted_blocks.append(
                            redactor.redact(
                                text,
                                entities,
                            )
                        )

                    save_as_docx(
                        redacted_blocks,
                        output_path,
                    )

                    output_bytes = output_path.read_bytes()

            st.success("Document redacted successfully.")

            st.subheader("Detection summary")

            if counts:
                for entity_type, count in sorted(
                    counts.items()
                ):
                    st.write(
                        f"{entity_type}: {count}"
                    )
            else:
                st.write("No supported PII was detected.")

            st.download_button(
                "Download redacted DOCX",
                data=output_bytes,
                file_name="redacted_document.docx",
                mime=(
                    "application/vnd.openxmlformats-officedocument."
                    "wordprocessingml.document"
                ),
            )

        except Exception as error:
            st.error(str(error))