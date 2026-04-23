"""
Notification Model — In-app notification system.

Powers the bell icon notification panel on the DashboardPage
with new match alerts, application updates, and network insights.
"""

from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Index, Integer, String, Text, func
from sqlalchemy.orm import relationship
from database.models.base import Base


class Notification(Base):
    """An in-app notification for a user."""

    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)

    title = Column(String(200), nullable=False)       # e.g. "New Match Found"
    message = Column(Text, nullable=True)              # Detailed notification body
    category = Column(String(50), nullable=True)       # match, application, network, system
    is_read = Column(Boolean, nullable=False, default=False)

    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    # Relationships
    user = relationship("User", back_populates="notifications")

    __table_args__ = (
        Index("idx_notifications_user_id", "user_id"),
        Index("idx_notifications_is_read", "is_read"),
        Index("idx_notifications_created", "created_at"),
    )

    def __repr__(self) -> str:
        return f"<Notification(id={self.id}, title='{self.title}', read={self.is_read})>"
