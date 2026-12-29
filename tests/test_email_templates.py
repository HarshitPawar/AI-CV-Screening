
from services.email.email_template import (
    recruiter_notification_template,
    candidate_shortlisted_template
)


def test_recruiter_email_template():

    subject, body = recruiter_notification_template(
        candidate_name="Test Candidate",
        candidate_email="test@example.com",
        job_title="Python Developer",
        match_score=85,
        decision="Shortlisted",
        matched_skills=["Python", "Django"],
        missing_skills=["Redis"]
    )

    assert "Test Candidate" in body
    assert "Python Developer" in subject
    assert "85" in body
    assert "Redis" in body


def test_candidate_email_template():

    subject, body = candidate_shortlisted_template(
        candidate_name="Test Candidate",
        job_title="Python Developer"
    )

    assert "Shortlisted" in subject
    assert "Test Candidate" in body
    assert "Python Developer" in body
    assert "not a final employment offer" in body
