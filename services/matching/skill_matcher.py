
from services.matching.skill_normalizer import (
    normalize_skill,
    get_related_skill_score,
)

from services.matching.semantic_matcher import (
    calculate_similarity_matrix,
)


# Tune this after evaluating your sample CVs.
SEMANTIC_MATCH_THRESHOLD = 0.70


def compare_skill_group(
    candidate_skills: list[str],
    target_skills: list[str]
) -> dict:

    candidate_skills = [
        skill.strip()
        for skill in candidate_skills
        if isinstance(skill, str) and skill.strip()
    ]

    target_skills = [
        skill.strip()
        for skill in target_skills
        if isinstance(skill, str) and skill.strip()
    ]

    # Preserve original labels while removing duplicate normalized skills.
    unique_candidates = {}
    for skill in candidate_skills:
        unique_candidates.setdefault(normalize_skill(skill), skill)

    unique_targets = {}
    for skill in target_skills:
        unique_targets.setdefault(normalize_skill(skill), skill)

    candidate_normalized = list(unique_candidates.keys())
    target_normalized = list(unique_targets.keys())

    matched = []
    missing = []
    details = []

    # Calculate semantic similarities once for this skill group.
    similarity_matrix = calculate_similarity_matrix(
        candidate_normalized,
        target_normalized
    ) if candidate_normalized and target_normalized else []

    for target_index, target in enumerate(target_normalized):

        target_original = unique_targets[target]

        best_match = None
        best_score = 0.0
        match_type = None

        for candidate_index, candidate in enumerate(candidate_normalized):

            candidate_original = unique_candidates[candidate]

            # 1. Exact or normalized alias match.
            if candidate == target:
                best_match = candidate_original
                best_score = 1.0
                match_type = "exact"
                break

            # 2. Known directional relationship.
            related_score = get_related_skill_score(
                candidate_original,
                target_original
            )

            if related_score is not None and related_score > best_score:
                best_match = candidate_original
                best_score = related_score
                match_type = "related"

            # 3. Semantic NLP similarity.
            semantic_score = similarity_matrix[
                target_index
            ][candidate_index]

            if (
                semantic_score >= SEMANTIC_MATCH_THRESHOLD
                and semantic_score > best_score
            ):
                best_match = candidate_original
                best_score = semantic_score
                match_type = "semantic"

        if best_match:
            matched.append(target_original)

            details.append({
                "required_skill": target_original,
                "candidate_skill": best_match,
                "match_type": match_type,
                "similarity": round(best_score, 4),
                "score": round(best_score * 100, 2)
            })

        else:
            missing.append(target_original)

            details.append({
                "required_skill": target_original,
                "candidate_skill": None,
                "match_type": "missing",
                "similarity": 0.0,
                "score": 0.0
            })

    score = (
        sum(item["score"] for item in details) / len(details)
        if details else 100.0
    )

    return {
        "matched_skills": matched,
        "missing_skills": missing,
        "skill_score": round(score, 2),
        "skill_match_details": details
    }


def compare_skills(
    candidate_skills: list[str],
    required_skills: list[str],
    preferred_skills: list[str]
) -> dict:

    required_result = compare_skill_group(
        candidate_skills,
        required_skills
    )

    preferred_result = compare_skill_group(
        candidate_skills,
        preferred_skills
    )

    return {
        "matched_required_skills":
            required_result["matched_skills"],

        "missing_required_skills":
            required_result["missing_skills"],

        "matched_preferred_skills":
            preferred_result["matched_skills"],

        "missing_preferred_skills":
            preferred_result["missing_skills"],

        "required_skill_score":
            required_result["skill_score"],

        "preferred_skill_score":
            preferred_result["skill_score"],

        "required_skill_match_details":
            required_result["skill_match_details"],

        "preferred_skill_match_details":
            preferred_result["skill_match_details"]
    }
