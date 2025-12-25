"""
Database configuration module.

This file sets up a simple SQLite database using SQLAlchemy.
It exposes:
- engine: the SQLAlchemy engine
- SessionLocal: dependency-friendly session factory
- Base: declarative base for ORM models

The file is intentionally lightweight so it can be imported by models
and FastAPI dependencies without circular imports.
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# SQLite database URL; for PostgreSQL you could use:
# postgresql+psycopg2://user:password@host:port/dbname
SQLALCHEMY_DATABASE_URL = "sqlite:///./fitness_app.db"

# For SQLite, check_same_thread must be False when using it with FastAPI / threading
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)

# SessionLocal is used in FastAPI dependencies to get a DB session per-request
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for ORM models
Base = declarative_base()


def get_db():
    """
    FastAPI dependency that yields a database session and
    closes it automatically after the request.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


