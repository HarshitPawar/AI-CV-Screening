
from services.dashboard_service import (
    get_dashboard_metrics,
    filter_screening_records
)


SAMPLE_RECORDS = [
    {
        "candidate_name": "Aarav Sharma",
        "candidate_email": "aarav@example.com",
        "job_title": "Python Developer",
        "match_score": 92,
        "decision": "Shortlisted"
    },
    {
        "candidate_name": "Priya Verma",
        "candidate_email": "priya@example.com",
        "job_title": "Python Developer",
        "match_score": 76,
        "decision": "Manual Review"
    },
    {
        "candidate_name": "Rahul Mehta",
        "candidate_email": "rahul@example.com",
        "job_title": "Python Developer",
        "match_score": 42,
        "decision": "Rejected"
    }
]


def test_dashboard_metrics():
    metrics = get_dashboard_metrics(SAMPLE_RECORDS)

    assert metrics["total"] == 3
    assert metrics["shortlisted"] == 1
    assert metrics["rejected"] == 1
    assert metrics["manual_review"] == 1
    assert metrics["average_score"] == 70


def test_filter_by_decision():
    results = filter_screening_records(
        SAMPLE_RECORDS,
        decision="Shortlisted"
    )

    assert len(results) == 1
    assert results[0]["candidate_name"] == "Aarav Sharma"


def test_filter_by_search():
    results = filter_screening_records(
        SAMPLE_RECORDS,
        search_query="priya"
    )

    assert len(results) == 1
    assert results[0]["candidate_name"] == "Priya Verma"


def test_filter_by_score():
    results = filter_screening_records(
        SAMPLE_RECORDS,
        min_score=70,
        max_score=100
    )

    assert len(results) == 2
