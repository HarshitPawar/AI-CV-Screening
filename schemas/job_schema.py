
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict


class JobRequirements(BaseModel):
    model_config = ConfigDict(extra="forbid")

    job_title: Optional[str] = None

    required_skills: list[str] = Field(default_factory=list)

    preferred_skills: list[str] = Field(default_factory=list)

    minimum_experience_years: Optional[float] = None

    education_requirements: list[str] = Field(default_factory=list)

    key_responsibilities: list[str] = Field(default_factory=list)

    relevant_project_keywords: list[str] = Field(default_factory=list)

    job_summary: Optional[str] = None
