import tempfile
from pathlib import Path

import streamlit as st

from src.pii_redactor.pipeline import RedactionPipeline


st.set_page_config(
    page_title="PII Redaction Tool",
    page_icon="🔐",
    layout="centered",
)

st.title("PII Redaction Tool")

st.write(
    "Upload a PDF or DOCX file. The application detects supported "
    "personally identifiable information and replaces it with synthetic data."
)

st.warning(
    "Use only documents you are authorised to process. "
    "Uploaded files are handled temporarily for redaction."
)

uploaded_file = st.file_uploader(
    "Upload a document",
    type=["pdf", "docx"],
)

if uploaded_file is not None:
    st.write(f"Selected file: `{uploaded_file.name}`")

    if st.button(
        "Redact document",
        type="primary",
        use_container_width=True,
    ):
        with st.spinner("Detecting and replacing PII..."):
            try:
                with tempfile.TemporaryDirectory() as temp_directory:
                    temp_path = Path(temp_directory)

                    input_path = temp_path / uploaded_file.name
                    output_path = temp_path / "redacted_document.docx"

                    input_path.write_bytes(uploaded_file.getvalue())

                    pipeline = RedactionPipeline()

                    detection_counts = pipeline.process(
                        input_path=input_path,
                        output_path=output_path,
                    )

                    output_bytes = output_path.read_bytes()

                st.success("Redaction completed.")

                if detection_counts:
                    st.subheader("Detected entity summary")

                    for entity_type, count in sorted(
                        detection_counts.items()
                    ):
                        st.write(
                            f"**{entity_type.replace('_', ' ').title()}:** "
                            f"{count}"
                        )
                else:
                    st.info("No supported PII entities were detected.")

                st.download_button(
                    label="Download redacted DOCX",
                    data=output_bytes,
                    file_name="redacted_document.docx",
                    mime=(
                        "application/vnd.openxmlformats-officedocument."
                        "wordprocessingml.document"
                    ),
                    use_container_width=True,
                )

            except Exception as error:
                st.error(
                    "The document could not be processed. "
                    f"Details: {error}"
                )

st.divider()

st.caption(
    "Supported categories include names, email addresses, phone numbers, "
    "companies, locations, SSNs, credit cards, dates of birth and IP addresses."
)