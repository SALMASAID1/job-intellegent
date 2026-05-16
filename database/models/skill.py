"""
Skill Model — Normalised skill reference table.

Skills extracted from job descriptions are stored as arrays on JobOffer,
but this table provides a canonical reference for dashboards and analytics.
"""

from sqlalchemy import Column, Integer, String
from database.models.base import Base, TimestampMixin


class Skill(Base, TimestampMixin):
    """Canonical skill reference with category labels."""

    __tablename__ = "skills"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False, unique=True)
    category = Column(String(50), nullable=True)  # DATA_SKILL, TOOL, ML_SKILL

    def __repr__(self) -> str:
        return f"<Skill(id={self.id}, name='{self.name}', category='{self.category}')>"
