
from services.decisions.decision_engine import evaluate_candidate


def test_complete_candidate_with_high_score():

    candidate = {
        "email": "candidate@example.com",
        "missing_fields": [],
        "extraction_notes": []
    }

    matching_result = {
        "match_score": 90,
        "verified_mandatory_failures": []
    }

    job = {}

    result = evaluate_candidate(
        candidate,
        matching_result,
        job
    )

    assert result["decision"] == "Shortlisted"


def test_candidate_with_missing_information():

    candidate = {
        "email": None,
        "missing_fields": ["email"],
        "extraction_notes": []
    }

    matching_result = {
        "match_score": 90,
        "verified_mandatory_failures": []
    }

    result = evaluate_candidate(
        candidate,
        matching_result,
        {}
    )

    assert result["decision"] == "Manual Review"


def test_candidate_with_low_score():

    candidate = {
        "email": "candidate@example.com",
        "missing_fields": [],
        "extraction_notes": []
    }

    matching_result = {
        "match_score": 30,
        "verified_mandatory_failures": []
    }

    result = evaluate_candidate(
        candidate,
        matching_result,
        {}
    )

    assert result["decision"] == "Manual Review"


def test_mandatory_failure_requires_review():

    candidate = {
        "email": "candidate@example.com",
        "missing_fields": [],
        "extraction_notes": []
    }

    matching_result = {
        "match_score": 90,
        "verified_mandatory_failures": [
            "Mandatory license not verified"
        ]
    }

    result = evaluate_candidate(
        candidate,
        matching_result,
        {}
    )

    assert result["decision"] == "Manual Review"
