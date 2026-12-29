
from services.matching.skill_matcher import compare_skills


def calculate_experience_score(
    candidate_experience: float | None,
    required_experience: float | None
) -> float:

    if required_experience is None or required_experience <= 0:
        return 100.0

    if candidate_experience is None:
        return 0.0

    return round(
        min(candidate_experience / required_experience, 1.0) * 100,
        2
    )


def calculate_education_score(
    candidate_education: list,
    required_education: list
) -> float:

    if not required_education:
        return 100.0

    candidate_text = " ".join(
        " ".join(
            str(value or "")
            for value in education.values()
        )
        for education in candidate_education
    ).lower()

    for requirement in required_education:
        if requirement.lower() in candidate_text:
            return 100.0

    return 0.0


def calculate_project_score(
    candidate_projects: list,
    project_keywords: list[str]
) -> float:

    if not project_keywords:
        return 100.0

    project_text = " ".join(
        (
            str(project.get("name") or "") + " " +
            str(project.get("description") or "") + " " +
            " ".join(project.get("technologies") or [])
        )
        for project in candidate_projects
    ).lower()

    matched = [
        keyword for keyword in project_keywords
        if keyword.lower() in project_text
    ]

    return round(
        len(matched) / len(project_keywords) * 100,
        2
    )


def match_candidate_to_job(
    candidate: dict,
    job: dict
) -> dict:

    skill_result = compare_skills(
        candidate.get("skills", []),
        job.get("required_skills", []),
        job.get("preferred_skills", [])
    )

    experience_score = calculate_experience_score(
        candidate.get("total_experience_years"),
        job.get("minimum_experience_years")
    )

    education_score = calculate_education_score(
        candidate.get("education", []),
        job.get("education_requirements", [])
    )

    project_score = calculate_project_score(
        candidate.get("projects", []),
        job.get("relevant_project_keywords", [])
    )

    final_score = (
        skill_result["required_skill_score"] * 0.50
        + skill_result["preferred_skill_score"] * 0.15
        + experience_score * 0.20
        + education_score * 0.10
        + project_score * 0.05
    )

    return {
        "match_score": round(final_score, 2),

        "required_skill_score":
            skill_result["required_skill_score"],

        "preferred_skill_score":
            skill_result["preferred_skill_score"],

        "experience_score": experience_score,
        "education_score": education_score,
        "project_score": project_score,

        "matched_required_skills":
            skill_result["matched_required_skills"],

        "missing_required_skills":
            skill_result["missing_required_skills"],

        "matched_preferred_skills":
            skill_result["matched_preferred_skills"],

        "missing_preferred_skills":
            skill_result["missing_preferred_skills"],

        # New fields: detailed NLP matching explanations.
        "required_skill_match_details":
            skill_result["required_skill_match_details"],

        "preferred_skill_match_details":
            skill_result["preferred_skill_match_details"]
    }


def generate_match_explanation(result: dict) -> str:

    explanation = []

    explanation.append("SKILL MATCHING:")

    for item in result.get("required_skill_match_details", []):

        if item["match_type"] == "missing":
            explanation.append(
                f"- {item['required_skill']}: No matching skill found."
            )
        else:
            explanation.append(
                f"- {item['required_skill']} matched with "
                f"{item['candidate_skill']} "
                f"({item['match_type']}, "
                f"{item['score']}%)."
            )

    explanation.append(
        f"\nRequired skill score: "
        f"{result['required_skill_score']}%"
    )

    explanation.append(
        f"Preferred skill score: "
        f"{result['preferred_skill_score']}%"
    )

    explanation.append(
        f"Experience score: {result['experience_score']}%"
    )

    explanation.append(
        f"Education score: {result['education_score']}%"
    )

    explanation.append(
        f"Project score: {result['project_score']}%"
    )

    explanation.append(
        f"\nOverall calculated match: "
        f"{result['match_score']}%"
    )

    return "\n".join(explanation)
