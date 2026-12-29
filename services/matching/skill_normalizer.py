
import re


SKILL_ALIASES = {
    "drf": "django rest framework",
    "django rest framework": "django rest framework",
    "rest api": "rest apis",
    "restful api": "rest apis",
    "rest apis": "rest apis",
    "ml": "machine learning",
    "gen ai": "generative ai",
    "genai": "generative ai",
    "postgres": "postgresql",
    "js": "javascript",
    "node js": "node.js",
    "nodejs": "node.js",
    "strong python programming": "python",
    "python programming": "python",
    "python development": "python",
    "sql and postgresql or mysql": "sql",
    "sql database": "sql",
    "git and debugging": "git",
    "django and django rest framework": "django",
    "rest api design and implementation": "rest apis",
    "api development": "rest apis",
}

# Directional relationships:
# Candidate skill -> JD requirement.
#
# These are related skills, not necessarily interchangeable.
RELATED_SKILLS = {
    "mysql": {
        "sql": 0.90,
    },
    "postgresql": {
        "sql": 0.90,
    },
    "sqlite": {
        "sql": 0.85,
    },
    "microsoft sql server": {
        "sql": 0.90,
    },
    "django rest framework": {
        "rest apis": 0.90,
    },
    "fastapi": {
        "rest apis": 0.85,
    },
    "flask": {
        "rest apis": 0.80,
    },
}


def normalize_skill(skill: str) -> str:
    if not isinstance(skill, str):
        return ""

    skill = skill.lower().strip()
    skill = re.sub(r"\s+", " ", skill)

    return SKILL_ALIASES.get(skill, skill)


def get_related_skill_score(
    candidate_skill: str,
    required_skill: str
) -> float | None:

    candidate = normalize_skill(candidate_skill)
    required = normalize_skill(required_skill)

    return RELATED_SKILLS.get(candidate, {}).get(required)
