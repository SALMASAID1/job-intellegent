"""
Database Base Model — SQLAlchemy 2.0 DeclarativeBase and TimestampMixin.

All ORM models inherit from Base and optionally use TimestampMixin
for automatic created_at/updated_at columns.
"""

from datetime import datetime
from sqlalchemy import DateTime, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    """SQLAlchemy 2.0 DeclarativeBase — root for all ORM models."""
    pass


class TimestampMixin:
    """
    Mixin that adds created_at and updated_at timestamp columns.
    
    - created_at: Set automatically by the database on INSERT
    - updated_at: Set automatically by SQLAlchemy on UPDATE
    """
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        onupdate=func.now(),
        nullable=True,
    )
