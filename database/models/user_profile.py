"""
User Profile Model — Extended career identity for the dashboard.

Stores the high-level career identity (name, headline, bio, skills, etc.)
that is displayed on the frontend ProfilePage and DashboardPage.
"""

from sqlalchemy import ARRAY, Column, ForeignKey, Index, Integer, String, Text
from sqlalchemy.orm import relationship
from database.models.base import Base, TimestampMixin


class UserProfile(Base, TimestampMixin):
    """Extended user profile shown on the dashboard and profile pages."""

    __tablename__ = "user_profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True)

    full_name = Column(String(200), nullable=True)
    headline = Column(String(200), nullable=True)         # e.g. "Senior Product Designer"
    location = Column(String(100), nullable=True)
    bio = Column(Text, nullable=True)
    resume_name = Column(String(255), nullable=True)      # Active resume filename
    resume_text = Column(Text, nullable=True)              # Raw extracted text

    # Skills array — mirrors the frontend skills list
    skills = Column(ARRAY(String), nullable=True, default=list)

    # Profile completeness (0-100)
    completeness_score = Column(Integer, nullable=False, default=0)

    # Relationships
    user = relationship("User", back_populates="profile")
    timeline_entries = relationship("UserTimeline", back_populates="profile", lazy="select",
                                    cascade="all, delete-orphan", order_by="UserTimeline.sort_order")
    education_entries = relationship("UserEducation", back_populates="profile", lazy="select",
                                     cascade="all, delete-orphan", order_by="UserEducation.sort_order")
    social_links = relationship("UserSocialLink", back_populates="profile", lazy="select",
                                 cascade="all, delete-orphan")

    __table_args__ = (
        Index("idx_user_profiles_user_id", "user_id"),
        Index("idx_user_profiles_location", "location"),
    )

    def __repr__(self) -> str:
        return f"<UserProfile(id={self.id}, user_id={self.user_id}, name='{self.full_name}')>"
