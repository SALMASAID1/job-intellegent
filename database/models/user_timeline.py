"""
User Timeline Model — Professional trajectory entries.

Each row represents one role in the user's career timeline,
displayed on the ProfilePage under "Professional Trajectory".
"""

from sqlalchemy import Column, ForeignKey, Index, Integer, String, Text
from sqlalchemy.orm import relationship
from database.models.base import Base, TimestampMixin


class UserTimeline(Base, TimestampMixin):
    """A single professional experience entry in a user's career timeline."""

    __tablename__ = "user_timeline"

    id = Column(Integer, primary_key=True, autoincrement=True)
    profile_id = Column(Integer, ForeignKey("user_profiles.id", ondelete="CASCADE"), nullable=False)

    title = Column(String(200), nullable=False)        # Job title
    company = Column(String(200), nullable=False)       # Company name
    period = Column(String(50), nullable=True)          # e.g. "2021 - Present"
    description = Column(Text, nullable=True)
    sort_order = Column(Integer, nullable=False, default=0)  # Display ordering

    # Relationship
    profile = relationship("UserProfile", back_populates="timeline_entries")

    __table_args__ = (
        Index("idx_user_timeline_profile_id", "profile_id"),
    )

    def __repr__(self) -> str:
        return f"<UserTimeline(id={self.id}, title='{self.title}', company='{self.company}')>"
