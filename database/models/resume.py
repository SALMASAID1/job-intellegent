"""
Resume Model — Uploaded and parsed CV records.

Tracks resume uploads, parsing status, and extracted metadata.
Used by the resume indexing flow on AuthPage and ProfileCard.
"""

from sqlalchemy import ARRAY, Column, ForeignKey, Index, Integer, String, Text
from sqlalchemy.orm import relationship
from database.models.base import Base, TimestampMixin


class Resume(Base, TimestampMixin):
    """Represents an uploaded and parsed resume/CV."""

    __tablename__ = "resumes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)

    original_filename = Column(String(255), nullable=False)
    mime_type = Column(String(100), nullable=True)
    storage_path = Column(String(500), nullable=True)
    file_hash = Column(String(128), unique=True, nullable=True)  # For dedup

    # Extracted data from resume parsing
    extracted_text = Column(Text, nullable=True)
    extracted_skills = Column(ARRAY(String), nullable=True)
    extracted_location = Column(String(100), nullable=True)
    extracted_title_preference = Column(String(200), nullable=True)

    parse_status = Column(String(30), nullable=False, default="processed")

    # Relationships
    user = relationship("User", back_populates="resumes")

    __table_args__ = (
        Index("idx_resumes_user_id", "user_id"),
        Index("idx_resumes_status", "parse_status"),
    )

    def __repr__(self) -> str:
        return f"<Resume(id={self.id}, filename='{self.original_filename}', status='{self.parse_status}')>"
