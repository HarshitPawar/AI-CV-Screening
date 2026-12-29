
import fitz

from PIL import Image
from io import BytesIO

from services.document_processing.pdf_extractor import (
    extract_text_from_pdf
)

from services.document_processing.ocr_engine import (
    extract_text_from_image
)


SUPPORTED_EXTENSIONS = {
    ".pdf",
    ".jpg",
    ".jpeg",
    ".png"
}


def process_document(
    filename: str,
    file_bytes: bytes
) -> dict:
    """
    Process a single PDF or image CV.
    """

    extension = "." + filename.rsplit(".", 1)[-1].lower()

    if extension not in SUPPORTED_EXTENSIONS:
        raise ValueError("Unsupported file format.")

    if not file_bytes:
        raise ValueError("Uploaded file is empty.")

    # Validate actual file content
    if extension == ".pdf":

        if not file_bytes.startswith(b"%PDF-"):
            raise ValueError("Invalid PDF file.")

        result = extract_text_from_pdf(file_bytes)

    else:

        # Validate that the file is a readable image
        try:
            image = Image.open(
                BytesIO(file_bytes)
            )
            image.verify()

        except Exception as error:
            raise ValueError(
                "Invalid or corrupted image file."
            ) from error

        extracted_text = extract_text_from_image(
            file_bytes
        )

        result = {
            "text": extracted_text,
            "total_pages": 1,
            "direct_pages": 0,
            "ocr_pages": 1,
            "extraction_method": "ocr"
        }

    return {
        "filename": filename,
        "text": result["text"],
        "total_pages": result["total_pages"],
        "direct_pages": result["direct_pages"],
        "ocr_pages": result["ocr_pages"],
        "extraction_method": result["extraction_method"],
        "status": (
            "success"
            if result["text"].strip()
            else "empty"
        )
    }


def process_multiple_documents(uploaded_files: list) -> list:
    """
    Process multiple uploaded CVs.

    Each file is processed independently.
    One failed file should not stop the batch.
    """

    results = []

    for uploaded_file in uploaded_files:

        try:

            file_bytes = uploaded_file.getvalue()

            result = process_document(
                filename=uploaded_file.name,
                file_bytes=file_bytes
            )

            results.append(result)

        except Exception as error:

            results.append({
                "filename": uploaded_file.name,
                "text": "",
                "total_pages": 0,
                "direct_pages": 0,
                "ocr_pages": 0,
                "extraction_method": "failed",
                "status": "failed",
                "error": str(error)
            })

    return results
