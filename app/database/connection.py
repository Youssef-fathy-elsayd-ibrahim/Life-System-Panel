"""Database connection and initialization utilities for Phase 1."""

from __future__ import annotations

from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker

from app.config import DATABASE_URL
from app.database.models import Base


def get_engine() -> Engine:
    """Create and return the SQLAlchemy engine for PostgreSQL."""
    return create_engine(DATABASE_URL, pool_pre_ping=True)


SessionLocal = sessionmaker(bind=get_engine(), autoflush=False, expire_on_commit=False)


def init_db() -> None:
    """Create all required tables for the Phase 1 database layer."""
    Base.metadata.create_all(bind=get_engine())


def check_database_connection() -> bool:
    """Return True when the configured PostgreSQL database is reachable."""
    try:
        with get_engine().connect() as connection:
            connection.execute(text("SELECT 1"))
        return True
    except Exception:
        return False


def get_session() -> Session:
    """Return a database session bound to the configured engine."""
    return SessionLocal()
