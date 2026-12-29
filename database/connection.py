
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

from config import settings


# Ensure the database directory exists.
Path("database").mkdir(parents=True, exist_ok=True)


# SQLite connection configuration.
engine = create_engine(
    settings.DATABASE_URL,
    connect_args={"check_same_thread": False}
    if settings.DATABASE_URL.startswith("sqlite")
    else {}
)


# Session factory.
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
    expire_on_commit=False
)


# Base class for all database models.
Base = declarative_base()


def init_db():
    """
    Create database tables if they do not exist.
    """

    # Import models so SQLAlchemy registers the tables.
    from database import models

    Base.metadata.create_all(bind=engine)


def get_db():
    """
    Provide a database session and close it safely.
    """

    db = SessionLocal()

    try:
        yield db

    finally:
        db.close()
