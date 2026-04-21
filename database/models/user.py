"""User model.

Minimal user table for optional authentication (signup/login).

Notes:
- Resume upload + recommendations must still work without authentication.
- This model is intentionally small for the academic MVP.
"""

from sqlalchemy import Column, Index, Integer, String

from database.models.base import Base, TimestampMixin


class User(Base, TimestampMixin):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String(320), nullable=False, unique=True)
    password_hash = Column(String(255), nullable=False)

    __table_args__ = (
        Index("idx_users_email", "email"),
    )

    def __repr__(self) -> str:
        return f"<User(id={self.id}, email='{self.email}')>"
