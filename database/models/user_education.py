"""
User Education Model — Education entries for the profile page.

Stores degree/school/year entries displayed under the
"Education" section on the ProfilePage.
"""

from sqlalchemy import Column, ForeignKey, Index, Integer, String
from sqlalchemy.orm import relationship
from database.models.base import Base, TimestampMixin


class UserEducation(Base, TimestampMixin):
    """A single education entry in a user's profile."""

    __tablename__ = "user_education"

    id = Column(Integer, primary_key=True, autoincrement=True)
    profile_id = Column(Integer, ForeignKey("user_profiles.id", ondelete="CASCADE"), nullable=False)

    degree = Column(String(200), nullable=False)        # e.g. "B.S. Computer Science"
    school = Column(String(200), nullable=False)         # e.g. "Stanford University"
    year = Column(String(10), nullable=True)             # e.g. "2019"
    sort_order = Column(Integer, nullable=False, default=0)

    # Relationship
    profile = relationship("UserProfile", back_populates="education_entries")

    __table_args__ = (
        Index("idx_user_education_profile_id", "profile_id"),
    )

    def __repr__(self) -> str:
        return f"<UserEducation(id={self.id}, degree='{self.degree}', school='{self.school}')>"
