"""
Skill Model — Normalised skill reference table.

Skills extracted from job descriptions are stored as arrays on JobOffer,
but this table provides a canonical reference for dashboards and analytics.
"""

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column
from database.models.base import Base, TimestampMixin


class Skill(Base, TimestampMixin):
    """Canonical skill reference with category labels."""

    __tablename__ = "skills"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)
    category: Mapped[str] = mapped_column(
        String(50), nullable=True
    )  # DATA_SKILL, TOOL, ML_SKILL

    def __repr__(self) -> str:
        return f"<Skill(id={self.id}, name='{self.name}', category='{self.category}')>"
