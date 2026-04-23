"""
Recommendation Models — Captures AI matching results.

RecommendationRun:  A single matching session (one "Recommend" call).
RecommendationItem: One scored job within a run.

These tables power the "AI Curated Picks" section on the dashboard
and allow users to revisit past recommendation results.
"""

from sqlalchemy import Column, ForeignKey, Index, Integer, Numeric, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship
from database.models.base import Base, TimestampMixin


class RecommendationRun(Base, TimestampMixin):
    """A single recommendation/matching session."""

    __tablename__ = "recommendation_runs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    profile_id = Column(Integer, ForeignKey("user_profiles.id", ondelete="SET NULL"), nullable=True)
    resume_id = Column(Integer, ForeignKey("resumes.id", ondelete="SET NULL"), nullable=True)

    query_text = Column(String(500), nullable=True)
    profile_snapshot = Column(JSONB, nullable=False, server_default="{}")
    result_count = Column(Integer, nullable=False, default=0)

    # Relationships
    items = relationship("RecommendationItem", back_populates="run", lazy="select",
                          cascade="all, delete-orphan", order_by="RecommendationItem.rank_position")

    __table_args__ = (
        Index("idx_recommendation_runs_user_id", "user_id"),
        Index("idx_recommendation_runs_created", "created_at"),
    )

    def __repr__(self) -> str:
        return f"<RecommendationRun(id={self.id}, user_id={self.user_id}, results={self.result_count})>"


class RecommendationItem(Base, TimestampMixin):
    """A single scored job result within a recommendation run."""

    __tablename__ = "recommendation_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    recommendation_run_id = Column(Integer, ForeignKey("recommendation_runs.id", ondelete="CASCADE"), nullable=False)
    job_offer_id = Column(Integer, ForeignKey("job_offers.id", ondelete="CASCADE"), nullable=False)

    rank_position = Column(Integer, nullable=False)
    score = Column(Numeric(6, 4), nullable=False)       # 0.0000 to 1.0000

    # Relationships
    run = relationship("RecommendationRun", back_populates="items")
    job_offer = relationship("JobOffer")

    __table_args__ = (
        Index("idx_recommendation_items_run_id", "recommendation_run_id"),
        Index("idx_recommendation_items_job_offer_id", "job_offer_id"),
    )

    def __repr__(self) -> str:
        return f"<RecommendationItem(id={self.id}, rank={self.rank_position}, score={self.score})>"
