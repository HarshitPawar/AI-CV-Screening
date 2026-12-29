
import fitz

from services.document_processing.ocr_engine import extract_text_from_image
from config import settings


def extract_text_from_pdf(file_bytes: bytes) -> dict:
    """
    Extract text from a PDF.

    Uses PyMuPDF for text-based pages and
    Tesseract OCR for scanned pages.
    """

    document = fitz.open(stream=file_bytes, filetype="pdf")

    if document.page_count > settings.MAX_PDF_PAGES:
        document.close()
        raise ValueError(
            f"PDF exceeds the maximum limit of "
            f"{settings.MAX_PDF_PAGES} pages."
        )

    extracted_pages = []
    ocr_pages = 0
    direct_pages = 0

    try:
        for page_number, page in enumerate(document):

            # Step 1: Direct text extraction
            page_text = page.get_text("text").strip()

            # Step 2: Check whether OCR is required
            if len(page_text) < settings.MIN_TEXT_CHARS:

                # Render PDF page into an image
                pixmap = page.get_pixmap(
                    dpi=settings.OCR_DPI,
                    alpha=False
                )

                image_bytes = pixmap.tobytes("png")

                # Step 3: Run OCR
                page_text = extract_text_from_image(
                    image_bytes
                )

                ocr_pages += 1

            else:
                direct_pages += 1

            extracted_pages.append(
                f"\n--- Page {page_number + 1} ---\n"
                f"{page_text}"
            )

    finally:
        document.close()

    full_text = "\n".join(extracted_pages).strip()

    return {
        "text": full_text,
        "total_pages": len(extracted_pages),
        "direct_pages": direct_pages,
        "ocr_pages": ocr_pages,
        "extraction_method": (
            "hybrid" if ocr_pages and direct_pages
            else "ocr" if ocr_pages
            else "direct"
        )
    }
