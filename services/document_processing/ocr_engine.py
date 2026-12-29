
import pytesseract

from io import BytesIO
from PIL import Image

from config import settings
from services.document_processing.image_processor import (
    preprocess_image
)


# Configure Tesseract executable
pytesseract.pytesseract.tesseract_cmd = (
    settings.TESSERACT_CMD
)


def extract_text_from_image(image_bytes: bytes) -> str:
    """
    Extract text from an image using Tesseract OCR.
    """

    try:
        # Preprocess image
        processed_image = preprocess_image(
            image_bytes
        )

        # OCR configuration
        custom_config = "--oem 3 --psm 6"

        # Extract text
        extracted_text = pytesseract.image_to_string(
            processed_image,
            lang=settings.OCR_LANGUAGE,
            config=custom_config
        )

        return extracted_text.strip()

    except Exception as error:

        raise RuntimeError(
            f"Image OCR failed: {str(error)}"
        ) from error
