"""
Saved Job Model — Bookmarked/favorited jobs.

Maps to the ❤️ save action on JobCards and the
"Recently Saved" section on the DashboardPage.
"""

from sqlalchemy import Column, DateTime, ForeignKey, Index, Integer, Text, func
from sqlalchemy.orm import relationship
from database.models.base import Base


class SavedJob(Base):
    """A job bookmarked/saved by a user."""

    __tablename__ = "saved_jobs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    job_offer_id = Column(Integer, ForeignKey("job_offers.id", ondelete="CASCADE"), nullable=False)

    notes = Column(Text, nullable=True)
    saved_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    # Relationships
    user = relationship("User", back_populates="saved_jobs")
    job_offer = relationship("JobOffer")

    __table_args__ = (
        Index("idx_saved_jobs_user_id", "user_id"),
        Index("idx_saved_jobs_job_offer_id", "job_offer_id"),
    )

    def __repr__(self) -> str:
        return f"<SavedJob(id={self.id}, user_id={self.user_id}, job_offer_id={self.job_offer_id})>"
