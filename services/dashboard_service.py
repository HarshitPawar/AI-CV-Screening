
from collections import Counter


def get_dashboard_metrics(records: list) -> dict:
    """Calculate dashboard statistics from screening records."""

    decisions = Counter(
        (record.get("decision") or "Manual Review").strip()
        for record in records
    )

    total = len(records)

    return {
        "total": total,
        "shortlisted": decisions.get("Shortlisted", 0),
        "rejected": decisions.get("Rejected", 0),
        "manual_review": decisions.get("Manual Review", 0),
        "average_score": (
            round(
                sum(float(r.get("match_score") or 0) for r in records)
                / total,
                2
            )
            if total else 0
        )
    }


def filter_screening_records(
    records: list,
    search_query: str = "",
    decision: str = "All",
    min_score: float = 0,
    max_score: float = 100
) -> list:
    """Filter records by candidate, email, decision and score."""

    filtered = []

    for record in records:
        name = str(record.get("candidate_name") or "")
        email = str(record.get("candidate_email") or "")
        job = str(record.get("job_title") or "")
        score = float(record.get("match_score") or 0)
        candidate_decision = record.get("decision") or "Manual Review"

        searchable_text = f"{name} {email} {job}".lower()

        if search_query.lower() not in searchable_text:
            continue

        if decision != "All" and candidate_decision != decision:
            continue

        if not min_score <= score <= max_score:
            continue

        filtered.append(record)

    return sorted(
        filtered,
        key=lambda record: float(record.get("match_score") or 0),
        reverse=True
    )
