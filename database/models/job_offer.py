"""
Job Offer Model — ORM model for the job_offers table.

Key design decisions:
- job_id is the SHA256 hash of the URL (deterministic deduplication)
- skills is a PostgreSQL TEXT[] array with GIN index for fast ANY() queries
- company_id is a foreign key to the companies table
"""

from sqlalchemy import ARRAY, Column, Float, ForeignKey, Index, Integer, String, Text
from sqlalchemy.orm import relationship
from database.models.base import Base, TimestampMixin


class JobOffer(Base, TimestampMixin):
    """Represents a scraped and processed job offer."""

    __tablename__ = "job_offers"

    id = Column(Integer, primary_key=True, autoincrement=True)

    # Deterministic dedup key — SHA256 of the URL
    job_id = Column(String(64), unique=True, nullable=False, index=True)

    title = Column(String(200), nullable=False)
    company_id = Column(Integer, ForeignKey("companies.id", ondelete="SET NULL"), nullable=True)
    location = Column(String(100), nullable=True)
    description = Column(Text, nullable=True)
    salary = Column(String(200), nullable=True)
    salary_min = Column(Float, nullable=True)
    salary_max = Column(Float, nullable=True)
    contract_type = Column(String(50), nullable=True)
    posted_date = Column(String(50), nullable=True)
    source = Column(String(50), nullable=False)
    url = Column(String(500), nullable=True)

    # Skills array — PostgreSQL TEXT[] with GIN index
    skills = Column(ARRAY(String), nullable=True, default=list)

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
