"""User model.

Minimal user table for optional authentication (signup/login).

Notes:
- Resume upload + recommendations must still work without authentication.
- This model is intentionally small for the academic MVP.
"""

from sqlalchemy import Column, Index, Integer, String
from sqlalchemy.orm import relationship

from database.models.base import Base, TimestampMixin


class User(Base, TimestampMixin):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String(320), nullable=False, unique=True)
    password_hash = Column(String(255), nullable=False)

    # Relationships to all user-owned entities
    profile = relationship("UserProfile", back_populates="user", uselist=False, lazy="select")
    resumes = relationship("Resume", back_populates="user", lazy="select")
    saved_jobs = relationship("SavedJob", back_populates="user", lazy="select")
    applications = relationship("JobApplication", back_populates="user", lazy="select")
    notifications = relationship("Notification", back_populates="user", lazy="select")

    __table_args__ = (
        Index("idx_users_email", "email"),
    )

    def __repr__(self) -> str:
        return f"<User(id={self.id}, email='{self.email}')>"
