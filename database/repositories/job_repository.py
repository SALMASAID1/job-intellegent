"""
Job Repository — Data access layer for JobOffer entities.

Provides upsert capability using the SHA256 job_id for deduplication.
"""

import logging
from typing import Optional, List
from sqlalchemy import select, text, cast, ARRAY, String, or_
from sqlalchemy.orm import Session, joinedload
from sqlalchemy.dialects.postgresql import insert as pg_insert, array as pg_array
from database.base_repository import BaseRepository
from database.models.job_offer import JobOffer

logger = logging.getLogger(__name__)


class JobRepository(BaseRepository[JobOffer]):
    """Repository for JobOffer CRUD + upsert operations."""

    def __init__(self, session: Session):
        super().__init__(session, JobOffer)

    def get_by_job_id(self, job_id: str) -> Optional[JobOffer]:
        """Find a job offer by its deterministic SHA256 job_id."""
        stmt = select(JobOffer).where(JobOffer.job_id == job_id)
        return self._session.execute(stmt).scalar_one_or_none()

    def get_by_source(self, source: str, limit: int = 100) -> List[JobOffer]:
        """Get all jobs from a specific source."""
        stmt = (
            select(JobOffer)
            .where(JobOffer.source == source)
            .limit(limit)
        )
        return list(self._session.execute(stmt).scalars().all())

    def search_by_skills(self, skills: List[str], limit: int = 50) -> List[JobOffer]:
        """
        Find jobs containing ANY of the given skills.
        Uses the GIN index on the skills array column.
        """
        if not skills:
            return []
        
        # Use func.any() — generates: 'skill' = any(job_offers.skills)
        from sqlalchemy import or_, func
        conditions = [
            func.array_position(JobOffer.skills, skill).isnot(None)
            for skill in skills
        ]
        stmt = (
            select(JobOffer)
            .where(or_(*conditions))
            .limit(limit)
        )
        return list(self._session.execute(stmt).scalars().all())

    def search_by_title(self, query: str, limit: int = 50) -> List[JobOffer]:
        """Case-insensitive search on job titles.

        Intended for the public DB search flow (e.g. "data engineer").
        """
        q = (query or "").strip()
        if not q:
            return []

        pattern = f"%{q}%"
        stmt = (
            select(JobOffer)
            .options(joinedload(JobOffer.company))
            .where(JobOffer.title.ilike(pattern))
            .order_by(JobOffer.created_at.desc())
            .limit(limit)
        )

        return list(self._session.execute(stmt).scalars().all())

    def upsert(self, job_data: dict) -> JobOffer:
        """
        Insert or update a job offer based on job_id.
        
        Uses PostgreSQL ON CONFLICT DO UPDATE for atomic upsert.
        
        Args:
            job_data: Dictionary with job fields including 'job_id'
            
        Returns:
            The upserted JobOffer instance
        """
        stmt = pg_insert(JobOffer).values(**job_data)

        # On conflict with job_id, update mutable fields
        stmt = stmt.on_conflict_do_update(
            index_elements=["job_id"],
            set_={
                "title": stmt.excluded.title,
                "description": stmt.excluded.description,
                "salary": stmt.excluded.salary,
                "salary_min": stmt.excluded.salary_min,
                "salary_max": stmt.excluded.salary_max,
                "contract_type": stmt.excluded.contract_type,
                "skills": stmt.excluded.skills,
                "location": stmt.excluded.location,
            },
        )
        self._session.execute(stmt)
        self._session.flush()

        # Return the upserted row
        return self.get_by_job_id(job_data["job_id"])

    def get_all_for_embedding(self) -> List[JobOffer]:
        """
        Get all jobs with descriptions for embedding generation.
        Ordered by creation date for deterministic FAISS index building.
        """
        stmt = (
            select(JobOffer)
            .where(JobOffer.description.isnot(None))
            .where(JobOffer.description != "")
            .order_by(JobOffer.id)
        )
        return list(self._session.execute(stmt).scalars().all())
