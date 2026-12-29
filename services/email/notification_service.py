
from config import settings

from database.repository import (
    update_notification_status
)

from services.email.email_service import send_email

from services.email.email_template import (
    recruiter_notification_template,
    candidate_shortlisted_template
)


def process_notification(
    screening_id: int,
    notification_type: str,
    recipient: str,
    subject: str,
    body: str,
    dry_run: bool = True
) -> dict:

    if not recipient:
        return {
            "status": "skipped",
            "message": "Recipient email is unavailable."
        }

    # Never send email when dry-run is enabled.
    if dry_run:

        return {
            "status": "dry_run",
            "message": f"Email preview prepared for {recipient}.",
            "recipient": recipient,
            "subject": subject,
            "body": body
        }

    # Atomically claim the notification.
    claimed = update_notification_status(
        screening_id,
        notification_type,
        "sending"
    )

    if not claimed:

        return {
            "status": "skipped",
            "message": "Already attempted or currently being sent."
        }

    try:

        send_email(
            recipient=recipient,
            subject=subject,
            body=body
        )

        update_notification_status(
            screening_id,
            notification_type,
            "sent"
        )

        return {
            "status": "sent",
            "message": "Email accepted by SMTP.",
            "recipient": recipient
        }

    except Exception as error:

        update_notification_status(
            screening_id,
            notification_type,
            "failed"
        )

        return {
            "status": "failed",
            "message": str(error)
        }


def notify_recruiter(
    record: dict,
    dry_run: bool = True
) -> dict:

    subject, body = recruiter_notification_template(
        candidate_name=record.get("candidate_name") or "Unknown",
        candidate_email=record.get("candidate_email") or "",
        job_title=record.get("job_title") or "",
        match_score=record.get("match_score", 0),
        decision=record.get("decision", "Manual Review"),
        matched_skills=record.get("matched_required_skills", []),
        missing_skills=record.get("missing_required_skills", [])
    )

    return process_notification(
        screening_id=record["screening_id"],
        notification_type="recruiter",
        recipient=settings.RECRUITER_EMAIL,
        subject=subject,
        body=body,
        dry_run=dry_run
    )


def notify_candidate(
    record: dict,
    dry_run: bool = True
) -> dict:

    # Candidate emails are only sent to shortlisted
    # candidates.
    if record.get("decision") != "Shortlisted":

        return {
            "status": "skipped",
            "message": "Candidate is not shortlisted."
        }

    subject, body = candidate_shortlisted_template(
        candidate_name=record.get("candidate_name") or "Candidate",
        job_title=record.get("job_title") or ""
    )

    return process_notification(
        screening_id=record["screening_id"],
        notification_type="candidate",
        recipient=record.get("candidate_email"),
        subject=subject,
        body=body,
        dry_run=dry_run
    )
