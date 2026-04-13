"""
Job Offer Model — ORM model for the job_offers table.

Key design decisions:
- job_id is the SHA256 hash of the URL (deterministic deduplication)
- skills is a PostgreSQL TEXT[] array with GIN index for fast ANY() queries
- company_id is a foreign key to the companies table
"""

from sqlalchemy import String, Float, Text, ARRAY, ForeignKey, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import Optional, List
from database.models.base import Base, TimestampMixin


class JobOffer(Base, TimestampMixin):
    """Represents a scraped and processed job offer."""

    __tablename__ = "job_offers"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)

    # Deterministic dedup key — SHA256 of the URL
    job_id: Mapped[str] = mapped_column(String(64), unique=True, nullable=False, index=True)

    title: Mapped[str] = mapped_column(String(200), nullable=False)
    company_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("companies.id", ondelete="SET NULL"), nullable=True
    )
    location: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    salary: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)
    salary_min: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    salary_max: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    contract_type: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    posted_date: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    source: Mapped[str] = mapped_column(String(50), nullable=False)
    url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)

    # Skills array — PostgreSQL TEXT[] with GIN index
    skills: Mapped[Optional[List[str]]] = mapped_column(
        ARRAY(String), nullable=True, default=list
    )

    # Relationship
    company = relationship("Company", back_populates="job_offers")

    # Table-level indexes
    __table_args__ = (
        Index("idx_jobs_title", "title"),
        Index("idx_jobs_location", "location"),
        Index("idx_jobs_source", "source"),
        Index("idx_jobs_skills", "skills", postgresql_using="gin"),
        Index("idx_jobs_created", "created_at"),
    )

    def __repr__(self) -> str:
        return f"<JobOffer(id={self.id}, job_id='{self.job_id[:8]}...', title='{self.title}')>"
