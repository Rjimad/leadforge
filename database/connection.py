"""Database connection and session management for LeadForge AI.

Provides SQLAlchemy engine, session factory, and database initialization.
"""

from __future__ import annotations

from pathlib import Path
from typing import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from config import settings


class Base(DeclarativeBase):
    """Base class for all SQLAlchemy models."""

    pass


# Create engine
engine = create_engine(
    settings.database_url,
    connect_args={"check_same_thread": False} if "sqlite" in settings.database_url else {},
    echo=settings.debug,
)

# Create session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db() -> Generator[Session, None, None]:
    """Get database session for dependency injection.

    Yields:
        Database session.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    """Initialize database tables."""
    from database.models import store, page, issue, report, email, log, lead  # noqa: F401

    Base.metadata.create_all(bind=engine)


def drop_all_tables() -> None:
    """Drop all database tables. Use with caution."""
    Base.metadata.drop_all(bind=engine)


def get_tenant_query(db: Session, model: type, tenant_id: str) -> Session:
    """Get a tenant-scoped query.

    Args:
        db: Database session.
        model: SQLAlchemy model class.
        tenant_id: Tenant identifier.

    Returns:
        Query filtered by tenant_id.
    """
    return db.query(model).filter(model.tenant_id == tenant_id)
