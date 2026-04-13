"""database.models.base

SQLAlchemy declarative base + shared mixins.

Important: Airflow 2.x pins SQLAlchemy 1.4, while the API/worker may use
SQLAlchemy 2.x. Using the classic declarative style keeps these models
compatible across both versions.
"""

from sqlalchemy import Column, DateTime, func
from sqlalchemy.orm import declarative_base


Base = declarative_base()


class TimestampMixin:
    """Adds created_at and updated_at timestamp columns."""

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    updated_at = Column(
        DateTime(timezone=True),
        onupdate=func.now(),
        nullable=True,
    )
