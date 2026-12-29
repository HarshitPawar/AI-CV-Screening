
from services.matching.skill_matcher import compare_skills


def test_mysql_matches_sql():

    result = compare_skills(
        candidate_skills=[
            "Python",
            "Django",
            "MySQL",
            "Django REST Framework"
        ],
        required_skills=[
            "Python",
            "Django",
            "SQL",
            "REST API"
        ],
        preferred_skills=[
            "Redis"
        ]
    )

    print("\nMatching result:")
    print(result)

    assert "SQL" in result["matched_required_skills"]
    assert "Python" in result["matched_required_skills"]
    assert "Django" in result["matched_required_skills"]

    assert "SQL" not in result["missing_required_skills"]

    assert result["required_skill_score"] > 0


if __name__ == "__main__":
    test_mysql_matches_sql()
