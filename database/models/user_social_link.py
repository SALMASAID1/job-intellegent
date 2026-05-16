"""
User Social Link Model — Social media links for the profile.

Stores LinkedIn, GitHub, Twitter, and other social links
displayed on the ProfilePage identity card.
"""

from sqlalchemy import Column, ForeignKey, Index, Integer, String
from sqlalchemy.orm import relationship
from database.models.base import Base, TimestampMixin


class UserSocialLink(Base, TimestampMixin):
    """A social media link attached to a user profile."""

    __tablename__ = "user_social_links"

    id = Column(Integer, primary_key=True, autoincrement=True)
    profile_id = Column(Integer, ForeignKey("user_profiles.id", ondelete="CASCADE"), nullable=False)

    platform = Column(String(50), nullable=False)       # linkedin, github, twitter, website
    url = Column(String(500), nullable=False)

    # Relationship
    profile = relationship("UserProfile", back_populates="social_links")

    __table_args__ = (
        Index("idx_user_social_links_profile_id", "profile_id"),
    )

    def __repr__(self) -> str:
        return f"<UserSocialLink(id={self.id}, platform='{self.platform}', url='{self.url}')>"
