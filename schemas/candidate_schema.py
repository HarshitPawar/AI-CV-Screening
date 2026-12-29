
from typing import Optional

from pydantic import BaseModel, Field, ConfigDict


class Education(BaseModel):

    model_config = ConfigDict(extra="forbid")

    degree: Optional[str] = None
    institution: Optional[str] = None
    graduation_year: Optional[int] = None
    field_of_study: Optional[str] = None


class WorkExperience(BaseModel):

    model_config = ConfigDict(extra="forbid")

    company: Optional[str] = None
    designation: Optional[str] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    description: Optional[str] = None


class Project(BaseModel):

    model_config = ConfigDict(extra="forbid")

    name: Optional[str] = None
    description: Optional[str] = None

    technologies: list[str] = Field(
        default_factory=list
    )


class CandidateProfile(BaseModel):

    model_config = ConfigDict(extra="forbid")

    full_name: Optional[str] = None

    email: Optional[str] = None

    phone: Optional[str] = None

    education: list[Education] = Field(
        default_factory=list
    )

    skills: list[str] = Field(
        default_factory=list
    )

    experience: list[WorkExperience] = Field(
        default_factory=list
    )

    total_experience_years: Optional[float] = None

    projects: list[Project] = Field(
        default_factory=list
    )

    missing_fields: list[str] = Field(
        default_factory=list
    )

    extraction_notes: list[str] = Field(
        default_factory=list
    )
