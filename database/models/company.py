"""
Company Model — ORM model for the companies table.
"""

from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from database.models.base import Base, TimestampMixin


class Company(Base, TimestampMixin):
    """Represents a company that has posted job offers."""

    __tablename__ = "companies"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(200), nullable=False, unique=True)

    # Relationship: One company → many job offers
    job_offers = relationship("JobOffer", back_populates="company", lazy="select")

    def __repr__(self) -> str:
        return f"<Company(id={self.id}, name='{self.name}')>"
