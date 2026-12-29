
import hashlib
import json

from sqlalchemy.orm import Session

from database.connection import SessionLocal

from database.models import (
    Job,
    Candidate,
    ScreeningResult
)


def generate_hash(value: str) -> str:
    """Generate SHA-256 hash."""

    return hashlib.sha256(
        value.encode("utf-8")
    ).hexdigest()


# ==========================================
# SAVE OR UPDATE JOB
# ==========================================

def save_job(jd_text: str, job_profile: dict) -> int:

    db: Session = SessionLocal()

    try:

        jd_hash = generate_hash(jd_text.strip())

        job = (
            db.query(Job)
            .filter(Job.jd_hash == jd_hash)
            .first()
        )

        if job:

            job.job_title = job_profile.get("job_title")
            job.description = jd_text
            job.requirements_json = json.dumps(job_profile)

        else:

            job = Job(
                job_title=job_profile.get("job_title"),
                description=jd_text,
                requirements_json=json.dumps(job_profile),
                jd_hash=jd_hash
            )

            db.add(job)

        db.commit()
        db.refresh(job)

        return job.id

    except Exception:

        db.rollback()
        raise

    finally:

        db.close()


# ==========================================
# SAVE OR UPDATE CANDIDATE
# ==========================================

def save_candidate(
    profile: dict,
    document: dict
) -> int:

    db: Session = SessionLocal()

    try:

        filename = document.get(
            "filename",
            "unknown.pdf"
        )

        extracted_text = document.get("text", "")

        # Same filename and same extracted text
        # produce the same hash.
        document_hash = generate_hash(
            filename + extracted_text
        )

        candidate = (
            db.query(Candidate)
            .filter(
                Candidate.document_hash == document_hash
            )
            .first()
        )

        if candidate is None:

            candidate = Candidate(
                document_hash=document_hash,
                cv_filename=filename,
                full_name=profile.get("full_name"),
                email=profile.get("email"),
                phone=profile.get("phone"),
                profile_json=json.dumps(profile),
                extraction_method=document.get(
                    "extraction_method"
                ),
                total_pages=document.get("total_pages", 0),
                processing_status="success"
            )

            db.add(candidate)

        else:

            candidate.full_name = profile.get("full_name")
            candidate.email = profile.get("email")
            candidate.phone = profile.get("phone")
            candidate.profile_json = json.dumps(profile)

            candidate.extraction_method = document.get(
                "extraction_method"
            )

            candidate.total_pages = document.get(
                "total_pages",
                0
            )

        db.commit()
        db.refresh(candidate)

        return candidate.id

    except Exception:

        db.rollback()
        raise

    finally:

        db.close()


# ==========================================
# SAVE OR UPDATE SCREENING RESULT
# ==========================================

def save_screening_result(
    job_id: int,
    candidate_id: int,
    result: dict
) -> int:

    db: Session = SessionLocal()

    try:

        screening = (
            db.query(ScreeningResult)
            .filter(
                ScreeningResult.job_id == job_id,
                ScreeningResult.candidate_id == candidate_id
            )
            .first()
        )

        matching_details = {
            key: value
            for key, value in result.items()
            if key not in [
                "decision_reasons",
                "review_flags",
                "explanation"
            ]
        }

        if screening is None:

            screening = ScreeningResult(
                job_id=job_id,
                candidate_id=candidate_id,
                match_score=result["match_score"],
                decision=result["decision"],
                matching_details_json=json.dumps(
                    matching_details
                ),
                explanation=result.get("explanation", ""),
                decision_reasons_json=json.dumps(
                    result.get("decision_reasons", [])
                ),
                review_flags_json=json.dumps(
                    result.get("review_flags", [])
                )
            )

            db.add(screening)

        else:

            screening.match_score = result["match_score"]
            screening.decision = result["decision"]

            screening.matching_details_json = json.dumps(
                matching_details
            )

            screening.explanation = result.get(
                "explanation",
                ""
            )

            screening.decision_reasons_json = json.dumps(
                result.get("decision_reasons", [])
            )

            screening.review_flags_json = json.dumps(
                result.get("review_flags", [])
            )

        db.commit()
        db.refresh(screening)

        return screening.id

    except Exception:

        db.rollback()
        raise

    finally:

        db.close()


# ==========================================
# FETCH ALL SCREENING RESULTS
# ==========================================

def get_all_screening_results() -> list:

    db: Session = SessionLocal()

    try:

        records = (
            db.query(ScreeningResult)
            .order_by(ScreeningResult.created_at.desc())
            .all()
        )

        results = []

        for record in records:

            results.append({

                "screening_id": record.id,

                "job_id": record.job_id,

                "candidate_id": record.candidate_id,

                "candidate_name": (
                    record.candidate.full_name
                ),

                "candidate_email": (
                    record.candidate.email
                ),

                "filename": (
                    record.candidate.cv_filename
                ),

                "job_title": record.job.job_title,

                "match_score": record.match_score,

                "decision": record.decision,

                "explanation": record.explanation,

                "decision_reasons": json.loads(
                    record.decision_reasons_json or "[]"
                ),

                "review_flags": json.loads(
                    record.review_flags_json or "[]"
                ),

                "recruiter_notification_status": (
                    record.recruiter_notification_status
                ),

                "candidate_notification_status": (
                    record.candidate_notification_status
                ),
                
                "matched_required_skills": json.loads(
                    record.matching_details_json or "{}"
                ).get("matched_required_skills", []),

                "missing_required_skills": json.loads(
                    record.matching_details_json or "{}"
                ).get("missing_required_skills", []),

                "preferred_skill_score": json.loads(
                    record.matching_details_json or "{}"
                ).get("preferred_skill_score", 0),
            })

        return results

    finally:

        db.close()



def update_notification_status(
    screening_id: int,
    notification_type: str,
    status: str
) -> bool:

    from sqlalchemy import update

    db: Session = SessionLocal()

    try:

        allowed_types = {
            "recruiter": "recruiter_notification_status",
            "candidate": "candidate_notification_status"
        }

        if notification_type not in allowed_types:
            raise ValueError("Invalid notification type.")

        column_name = allowed_types[notification_type]

        status_column = getattr(
            ScreeningResult,
            column_name
        )

        # Claim a notification only if it has never
        # been attempted. This prevents concurrent
        # workers from sending the same notification.

        if status == "sending":

            query = (
                update(ScreeningResult)
                .where(
                    ScreeningResult.id == screening_id,
                    status_column == "not_sent"
                )
                .values(**{column_name: "sending"})
            )

            result = db.execute(query)

            db.commit()

            return result.rowcount == 1

        # Update only notifications currently marked
        # as sending.

        query = (
            update(ScreeningResult)
            .where(
                ScreeningResult.id == screening_id,
                status_column == "sending"
            )
            .values(**{column_name: status})
        )

        result = db.execute(query)

        db.commit()

        return result.rowcount == 1

    except Exception:

        db.rollback()
        raise

    finally:

        db.close()

