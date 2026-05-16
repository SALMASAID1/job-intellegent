"""
Job Application Model — Application tracking.

Tracks the lifecycle of job applications from draft to offer.
Displayed in the "Application Tracking" section on the DashboardPage.
"""

from sqlalchemy import Column, DateTime, ForeignKey, Index, Integer, String, Text
from sqlalchemy.orm import relationship
from database.models.base import Base, TimestampMixin


class JobApplication(Base, TimestampMixin):
    """Tracks a user's application to a specific job offer."""

    __tablename__ = "job_applications"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    job_offer_id = Column(Integer, ForeignKey("job_offers.id", ondelete="CASCADE"), nullable=False)

    # Application lifecycle: draft → applied → under_review → interviewing → offer_received → rejected
    status = Column(String(30), nullable=False, default="draft")
    source = Column(String(50), nullable=True)       # e.g. "direct", "referral", "platform"
    notes = Column(Text, nullable=True)
    applied_at = Column(DateTime(timezone=True), nullable=True)

    # Relationships
    user = relationship("User", back_populates="applications")
    job_offer = relationship("JobOffer")

    __table_args__ = (
        Index("idx_job_applications_user_id", "user_id"),
        Index("idx_job_applications_status", "status"),
        Index("idx_job_applications_job_offer_id", "job_offer_id"),
    )

    def __repr__(self) -> str:
        return f"<JobApplication(id={self.id}, status='{self.status}')>"
