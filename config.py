import os

from dotenv import load_dotenv

load_dotenv()


class Settings:

    PROJECT_NAME = "AI CV Screening System"

    GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

    GEMINI_MODEL = os.getenv(
        "GEMINI_MODEL",
        "gemini-2.5-flash"
    )

    UPLOAD_DIR = "data/uploads"

    PROCESSED_DIR = "data/processed"

    SAMPLE_CV_DIR = "data/sample_cvs"

    DATABASE_URL = "sqlite:///database/cv_screening.db"

    MAX_FILE_SIZE_MB = 10

    ALLOWED_EXTENSIONS = [
        "pdf",
        "jpg",
        "jpeg",
        "png"
    ]

    EMAIL_DRY_RUN = True


    TESSERACT_CMD = os.getenv(
    "TESSERACT_CMD",
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
    )

    OCR_LANGUAGE = "eng"

    OCR_DPI = 250

    MIN_TEXT_CHARS = 30

    MAX_PDF_PAGES = 20

    SHORTLIST_THRESHOLD = 75
    MANUAL_REVIEW_THRESHOLD = 40

    # Keep automatic rejection disabled by default.
    ENABLE_AUTOMATIC_REJECTION = False


    SMTP_HOST = os.getenv("SMTP_HOST", "smtp.gmail.com")
    SMTP_PORT = int(os.getenv("SMTP_PORT", "465"))

    SENDER_EMAIL = os.getenv("SENDER_EMAIL")
    SENDER_PASSWORD = os.getenv("SENDER_PASSWORD")

    RECRUITER_EMAIL = os.getenv("RECRUITER_EMAIL")

    EMAIL_DRY_RUN = (
        os.getenv("EMAIL_DRY_RUN", "True").lower() == "true"
    )


settings = Settings()