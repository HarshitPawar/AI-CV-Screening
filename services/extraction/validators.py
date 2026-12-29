
import re


EMAIL_PATTERN = re.compile(
    r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
)


PHONE_PATTERN = re.compile(
    r"(?<!\w)(?:\+?\d[\d\s().-]{6,18}\d)(?!\w)"
)


def extract_email(text: str) -> str | None:

    match = EMAIL_PATTERN.search(text)

    if match:
        return match.group(0).lower()

    return None


def extract_phone(text: str) -> str | None:

    matches = PHONE_PATTERN.findall(text)

    for match in matches:

        digits = re.sub(r"\D", "", match)

        # International phone number length
        if 7 <= len(digits) <= 15:

            return match.strip()

    return None


def validate_email(email: str | None) -> bool:

    if not email:
        return False

    return bool(EMAIL_PATTERN.fullmatch(email))


def validate_phone(phone: str | None) -> bool:

    if not phone:
        return False

    digits = re.sub(r"\D", "", phone)

    return 7 <= len(digits) <= 15
