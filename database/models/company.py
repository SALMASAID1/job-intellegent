"""
Company Model — ORM model for the companies table.
"""

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from database.models.base import Base, TimestampMixin


class Company(Base, TimestampMixin):
    """Represents a company that has posted job offers."""

    __tablename__ = "companies"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False, unique=True)

    # Relationship: One company → many job offers
    job_offers = relationship("JobOffer", back_populates="company", lazy="select")

    def __repr__(self) -> str:
        return f"<Company(id={self.id}, name='{self.name}')>"
