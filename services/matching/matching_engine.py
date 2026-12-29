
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

    strengths = skill_result["matched_required_skills"]
    gaps = skill_result["missing_required_skills"]

    return {
        "match_score": round(final_score, 2),
        "required_skill_score": skill_result["required_skill_score"],
        "preferred_skill_score": skill_result["preferred_skill_score"],
        "experience_score": experience_score,
        "education_score": education_score,
        "project_score": project_score,
        "matched_required_skills": strengths,
        "missing_required_skills": gaps,
        "matched_preferred_skills":
            skill_result["matched_preferred_skills"],
        "missing_preferred_skills":
            skill_result["missing_preferred_skills"]
    }


def generate_match_explanation(result: dict) -> str:

    matched = result["matched_required_skills"]
    missing = result["missing_required_skills"]

    explanation = []

    if matched:
        explanation.append(
            "Matching required skills: " + ", ".join(matched)
        )

    if missing:
        explanation.append(
            "Missing required skills: " + ", ".join(missing)
        )

    explanation.append(
        f"Experience score: {result['experience_score']}%"
    )

    explanation.append(
        f"Education score: {result['education_score']}%"
    )

    explanation.append(
        f"Overall calculated match: {result['match_score']}%"
    )

    return "\n".join(explanation)
