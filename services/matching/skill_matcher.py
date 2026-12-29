
import re


SKILL_ALIASES = {
    "drf": "django rest framework",
    "django rest framework": "django rest framework",
    "rest api": "rest apis",
    "restful api": "rest apis",
    "ml": "machine learning",
    "gen ai": "generative ai",
    "genai": "generative ai",
    "postgres": "postgresql",
    "js": "javascript",
}


def normalize_skill(skill: str) -> str:
    skill = skill.lower().strip()
    skill = re.sub(r"\s+", " ", skill)

    return SKILL_ALIASES.get(skill, skill)


def compare_skills(
    candidate_skills: list[str],
    required_skills: list[str],
    preferred_skills: list[str]
) -> dict:

    candidate_set = {
        normalize_skill(skill)
        for skill in candidate_skills
    }

    required_set = {
        normalize_skill(skill)
        for skill in required_skills
    }

    preferred_set = {
        normalize_skill(skill)
        for skill in preferred_skills
    }

    matched_required = sorted(candidate_set & required_set)
    missing_required = sorted(required_set - candidate_set)

    matched_preferred = sorted(candidate_set & preferred_set)
    missing_preferred = sorted(preferred_set - candidate_set)

    required_score = (
        len(matched_required) / len(required_set) * 100
        if required_set else 100.0
    )

    preferred_score = (
        len(matched_preferred) / len(preferred_set) * 100
        if preferred_set else 100.0
    )

    return {
        "matched_required_skills": matched_required,
        "missing_required_skills": missing_required,
        "matched_preferred_skills": matched_preferred,
        "missing_preferred_skills": missing_preferred,
        "required_skill_score": round(required_score, 2),
        "preferred_skill_score": round(preferred_score, 2)
    }
