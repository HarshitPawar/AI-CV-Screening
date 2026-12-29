
import cv2
import numpy as np

from PIL import Image
from io import BytesIO


def preprocess_image(image_bytes: bytes) -> Image.Image:
    """
    Preprocess an uploaded image for OCR.
    """

    # Load image
    image = Image.open(
        BytesIO(image_bytes)
    ).convert("RGB")

    # Convert PIL image to NumPy array
    image_array = np.array(image)

    # Convert RGB to grayscale
    gray = cv2.cvtColor(
        image_array,
        cv2.COLOR_RGB2GRAY
    )

    # Remove image noise
    denoised = cv2.GaussianBlur(
        gray,
        (3, 3),
        0
    )

    # Improve text contrast
    threshold = cv2.adaptiveThreshold(
        denoised,
        255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY,
        31,
        11
    )

    # Convert NumPy array back to PIL
    processed_image = Image.fromarray(threshold)

    return processed_image
