
from functools import lru_cache

from sentence_transformers import SentenceTransformer, util


MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


@lru_cache(maxsize=1)
def get_embedding_model():
    """
    Load the NLP model once and reuse it.
    The model runs locally after its first download.
    """
    return SentenceTransformer(MODEL_NAME)


def calculate_similarity_matrix(
    candidate_skills: list[str],
    required_skills: list[str]
) -> list[list[float]]:

    if not candidate_skills or not required_skills:
        return []

    model = get_embedding_model()

    candidate_embeddings = model.encode(
        candidate_skills,
        convert_to_tensor=True,
        normalize_embeddings=True
    )

    required_embeddings = model.encode(
        required_skills,
        convert_to_tensor=True,
        normalize_embeddings=True
    )

    similarities = util.cos_sim(
        required_embeddings,
        candidate_embeddings
    )

    return [
        [
            max(0.0, min(1.0, float(score)))
            for score in row
        ]
        for row in similarities.tolist()
    ]
