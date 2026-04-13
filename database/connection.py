"""
Database Connection — SessionFactory with connection pooling.

Usage:
    from database.connection import SessionFactory
    
    session = SessionFactory.get_session()
    # ... use session ...
    session.close()
    
    # Or as context manager:
    with SessionFactory.session_scope() as session:
        repo = JobRepository(session)
        repo.upsert(job)
"""

import os
import logging
from contextlib import contextmanager
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from database.models.base import Base

logger = logging.getLogger(__name__)


class SessionFactory:
    """
    Thread-safe singleton for SQLAlchemy engine and session creation.
    
    Connection URL is read from DATABASE_URL environment variable.
    Pool is configured for production use with pre-ping and overflow.
    """
    _engine = None
    _SessionLocal = None

    @classmethod
    def get_engine(cls):
        """Get or create the SQLAlchemy engine (singleton)."""
        if cls._engine is None:
            database_url = os.environ.get("DATABASE_URL")
            if not database_url:
                raise ValueError(
                    "DATABASE_URL environment variable is not set. "
                    "Example: postgresql://user:pass@localhost:5432/job_intelligent"
                )
            cls._engine = create_engine(
                database_url,
                pool_size=10,
                max_overflow=20,
                pool_pre_ping=True,  # Detect stale connections
                echo=False,  # Set to True for SQL debugging
            )
            logger.info(f"Database engine created: {database_url.split('@')[-1]}")
        return cls._engine

    @classmethod
    def get_session(cls) -> Session:
        """Create a new database session."""
        if cls._SessionLocal is None:
            cls._SessionLocal = sessionmaker(bind=cls.get_engine())
        return cls._SessionLocal()

    @classmethod
    @contextmanager
    def session_scope(cls):
        """
        Context manager for database sessions with automatic commit/rollback.
        
        Usage:
            with SessionFactory.session_scope() as session:
                session.add(obj)
        """
        session = cls.get_session()
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    @classmethod
    def create_all_tables(cls):
        """Create all tables defined in ORM models (development only)."""
        Base.metadata.create_all(cls.get_engine())
        logger.info("All database tables created successfully")

    @classmethod
    def reset(cls):
        """Reset the singleton (for testing)."""
        if cls._engine:
            cls._engine.dispose()
        cls._engine = None
        cls._SessionLocal = None
