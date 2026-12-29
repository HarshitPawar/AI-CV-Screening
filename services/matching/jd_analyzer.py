
import json
from google import genai
from google.genai import types

from config import settings
from schemas.job_schema import JobRequirements


def get_gemini_client():
    if not settings.GOOGLE_API_KEY:
        raise ValueError("GOOGLE_API_KEY is missing.")

    return genai.Client(api_key=settings.GOOGLE_API_KEY)


def analyze_job_description(jd_text: str) -> JobRequirements:

    if not jd_text or not jd_text.strip():
        raise ValueError("Job description cannot be empty.")

    client = get_gemini_client()

    prompt = f"""
    You are an expert recruitment analyst.

    Analyze the following job description and extract
    structured recruitment requirements.

    Return ONLY valid JSON.

    Rules:
    1. Separate required skills from preferred skills.
    2. Extract minimum experience in years.
    3. Extract education requirements.
    4. Extract important job responsibilities.
    5. Extract technologies and keywords relevant to projects.
    6. Do not invent requirements.
    7. If information is unavailable, use null or an empty list.

    Expected JSON structure:

    {{
        "job_title": null,
        "required_skills": [],
        "preferred_skills": [],
        "minimum_experience_years": null,
        "education_requirements": [],
        "key_responsibilities": [],
        "relevant_project_keywords": [],
        "job_summary": null
    }}

    JOB DESCRIPTION:
    {jd_text}
    """

    response = client.models.generate_content(
        model=settings.GEMINI_MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(
            temperature=0.1,
            response_mime_type="application/json",
            max_output_tokens=3000
        )
    )

    if not response.text:
        raise ValueError("Gemini returned an empty response.")

    try:
        data = json.loads(response.text)
        return JobRequirements.model_validate(data)

    except Exception as error:
        raise ValueError(
            f"Failed to parse job requirements: {error}"
        ) from error
