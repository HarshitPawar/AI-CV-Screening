
from datetime import datetime

from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    Text,
    DateTime,
    ForeignKey,
    UniqueConstraint
)

from sqlalchemy.orm import relationship

from database.connection import Base


# ==========================================
# JOB TABLE
# ==========================================

class Job(Base):

    __tablename__ = "jobs"

    id = Column(Integer, primary_key=True, index=True)

    job_title = Column(String(255), nullable=True)

    description = Column(Text, nullable=False)

    requirements_json = Column(Text, nullable=False)

    jd_hash = Column(String(64), unique=True, index=True, nullable=False)

    created_at = Column(
        DateTime,
        default=datetime.utcnow
    )

    updated_at = Column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow
    )

    screening_results = relationship(
        "ScreeningResult",
        back_populates="job"
    )


# ==========================================
# CANDIDATE TABLE
# ==========================================

class Candidate(Base):

    __tablename__ = "candidates"

    id = Column(Integer, primary_key=True, index=True)

    # Hash of filename + extracted text.
    # Prevents duplicate records when the same CV
    # is processed again.
    document_hash = Column(
        String(64),
        unique=True,
        index=True,
        nullable=False
    )

    cv_filename = Column(String(255), nullable=False)

    full_name = Column(String(255), nullable=True)

    email = Column(String(255), nullable=True)

    phone = Column(String(50), nullable=True)

    profile_json = Column(Text, nullable=False)

    extraction_method = Column(String(50), nullable=True)

    total_pages = Column(Integer, default=0)

    processing_status = Column(
        String(50),
        default="success"
    )

    created_at = Column(
        DateTime,
        default=datetime.utcnow
    )

    screening_results = relationship(
        "ScreeningResult",
        back_populates="candidate"
    )


# ==========================================
# SCREENING RESULT TABLE
# ==========================================

class ScreeningResult(Base):

    __tablename__ = "screening_results"

    id = Column(Integer, primary_key=True, index=True)

    job_id = Column(
        Integer,
        ForeignKey("jobs.id"),
        nullable=False
    )

    candidate_id = Column(
        Integer,
        ForeignKey("candidates.id"),
        nullable=False
    )

    match_score = Column(Float, nullable=False)

    decision = Column(String(50), nullable=False)

    matching_details_json = Column(Text, nullable=False)

    explanation = Column(Text, nullable=True)

    decision_reasons_json = Column(Text, nullable=True)

    review_flags_json = Column(Text, nullable=True)

    # Reserved for Phase 7 email automation.
    recruiter_notification_status = Column(
        String(30),
        default="not_sent"
    )

    candidate_notification_status = Column(
        String(30),
        default="not_sent"
    )

    created_at = Column(
        DateTime,
        default=datetime.utcnow
    )

    updated_at = Column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow
    )

    job = relationship(
        "Job",
        back_populates="screening_results"
    )

    candidate = relationship(
        "Candidate",
        back_populates="screening_results"
    )

    __table_args__ = (
        UniqueConstraint(
            "job_id",
            "candidate_id",
            name="unique_candidate_job_screening"
        ),
    )
