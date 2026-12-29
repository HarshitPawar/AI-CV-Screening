
from config import settings


def evaluate_candidate(
    candidate: dict,
    matching_result: dict,
    job: dict
) -> dict:

    score = matching_result.get("match_score", 0)

    reasons = []
    review_flags = []

    # 1. Check whether candidate information is complete.

    missing_fields = candidate.get("missing_fields", [])

    if missing_fields:
        review_flags.append(
            "Candidate profile has missing fields: "
            + ", ".join(missing_fields)
        )

    # 2. Check extraction notes.

    extraction_notes = candidate.get("extraction_notes", [])

    if extraction_notes:
        review_flags.append(
            "Candidate profile contains extraction warnings."
        )

    # 3. Check contact information.

    if not candidate.get("email"):
        review_flags.append("Candidate email is unavailable.")

    # 4. Check whether matching information is valid.

    if score < 0 or score > 100:
        review_flags.append("Invalid matching score.")

    # 5. Determine whether the candidate has failed
    # an explicitly mandatory requirement.
    #
    # Do not infer mandatory status from a normal
    # required-skills list without recruiter approval.

    verified_failures = matching_result.get(
        "verified_mandatory_failures", []
    )

    if verified_failures:
        decision = "Manual Review"

        reasons.extend(verified_failures)
        reasons.append(
            "A mandatory requirement needs recruiter verification."
        )

    # 6. Incomplete or uncertain profiles need review.

    elif review_flags:
        decision = "Manual Review"

        reasons.append(
            "Candidate information needs verification."
        )

    # 7. Decide based on the score.

    elif score >= settings.SHORTLIST_THRESHOLD:
        decision = "Shortlisted"

        reasons.append(
            "Candidate meets the configured screening score."
        )

    else:
        decision = "Manual Review"

        reasons.append(
            "Candidate score is below the shortlist threshold."
        )

    return {
        "decision": decision,
        "match_score": score,
        "reasons": reasons,
        "review_flags": review_flags,
        "verified_mandatory_failures": verified_failures
    }
