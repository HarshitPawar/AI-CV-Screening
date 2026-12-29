

def recruiter_notification_template(
    candidate_name: str,
    candidate_email: str,
    job_title: str,
    match_score: float,
    decision: str,
    matched_skills: list,
    missing_skills: list
) -> tuple[str, str]:

    subject = (
        f"CV Screening Update: {candidate_name} - "
        f"{job_title or 'Job Application'}"
    )

    body = f"""
Hello Recruiter,

A candidate has been evaluated by the AI CV Screening System.

CANDIDATE DETAILS
-----------------
Name: {candidate_name}
Email: {candidate_email or "Not available"}

JOB DETAILS
-----------
Position: {job_title or "Not specified"}

SCREENING RESULTS
-----------------
Match Score: {match_score}%
Decision: {decision}

Matched Required Skills:
{", ".join(matched_skills) or "None"}

Missing Required Skills:
{", ".join(missing_skills) or "None"}

Please review the candidate profile and make the
final recruitment decision.

This is an automated screening notification.

Regards,
AI CV Screening System
"""

    return subject, body



def candidate_shortlisted_template(
    candidate_name: str,
    job_title: str
) -> tuple[str, str]:

    subject = "Application Update - Shortlisted"

    body = f"""
Dear {candidate_name or "Candidate"},

Thank you for applying for the position of
{job_title or "the advertised position"}.

We are pleased to inform you that your profile
has been shortlisted for further consideration.

Our recruitment team will contact you with
information about the next steps.

Please note that this is a shortlisting update,
not a final employment offer.

Best Regards,
Recruitment Team
"""

    return subject, body
