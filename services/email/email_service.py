
import smtplib

from email.message import EmailMessage

from config import settings


def send_email(
    recipient: str,
    subject: str,
    body: str
) -> None:
    """
    Send a plain-text email through SMTP over SSL.
    """

    if not settings.SENDER_EMAIL:
        raise ValueError("SENDER_EMAIL is not configured.")

    if not settings.SENDER_PASSWORD:
        raise ValueError("SENDER_PASSWORD is not configured.")

    if not recipient:
        raise ValueError("Recipient email is missing.")

    message = EmailMessage()

    message["From"] = settings.SENDER_EMAIL
    message["To"] = recipient
    message["Subject"] = subject

    message.set_content(body)

    # Gmail SMTP over SSL.
    with smtplib.SMTP_SSL(
        settings.SMTP_HOST,
        settings.SMTP_PORT,
        timeout=20
    ) as server:

        server.login(
            settings.SENDER_EMAIL,
            settings.SENDER_PASSWORD
        )

        server.send_message(message)
