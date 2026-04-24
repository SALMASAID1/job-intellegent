"""Interaction Repository.

Handles user interactions: applications, saved jobs, notifications, and recommendations.
"""

from typing import List

from sqlalchemy import select, update
from sqlalchemy.orm import Session, joinedload

from database.base_repository import BaseRepository
from database.models.job_application import JobApplication
from database.models.saved_job import SavedJob
from database.models.notification import Notification
from database.models.recommendation import RecommendationRun, RecommendationItem


class ApplicationRepository(BaseRepository[JobApplication]):
    def __init__(self, session: Session):
        super().__init__(session, JobApplication)

    def get_by_user(self, user_id: int) -> List[JobApplication]:
        """Get all applications for a user, including job offer info."""
        stmt = (
            select(JobApplication)
            .where(JobApplication.user_id == user_id)
            .options(joinedload(JobApplication.job_offer))
            .order_by(JobApplication.applied_at.desc())
        )
        return list(self._session.execute(stmt).scalars().all())

    def apply_to_job(self, user_id: int, job_id: int) -> JobApplication:
        """Create a new application for a job."""
        # Check if already applied
        stmt = select(JobApplication).where(JobApplication.user_id == user_id, JobApplication.job_offer_id == job_id)
        existing = self._session.execute(stmt).scalar_one_or_none()
        if existing:
            return existing
            
        new_app = JobApplication(user_id=user_id, job_offer_id=job_id, status="pending")
        self._session.add(new_app)
        self._session.flush()
        return new_app


class SavedJobRepository(BaseRepository[SavedJob]):
    def __init__(self, session: Session):
        super().__init__(session, SavedJob)

    def get_by_user(self, user_id: int) -> List[SavedJob]:
        stmt = (
            select(SavedJob)
            .where(SavedJob.user_id == user_id)
            .options(joinedload(SavedJob.job_offer))
            .order_by(SavedJob.saved_at.desc())
        )
        return list(self._session.execute(stmt).scalars().all())

    def toggle_saved_job(self, user_id: int, job_id: int) -> bool:
        """Toggles a saved job. Returns True if saved, False if unsaved."""
        stmt = select(SavedJob).where(SavedJob.user_id == user_id, SavedJob.job_offer_id == job_id)
        existing = self._session.execute(stmt).scalar_one_or_none()
        
        if existing:
            self._session.delete(existing)
            self._session.flush()
            return False
        else:
            new_save = SavedJob(user_id=user_id, job_offer_id=job_id)
            self._session.add(new_save)
            self._session.flush()
            return True


class NotificationRepository(BaseRepository[Notification]):
    def __init__(self, session: Session):
        super().__init__(session, Notification)

    def get_unread_for_user(self, user_id: int) -> List[Notification]:
        stmt = (
            select(Notification)
            .where(Notification.user_id == user_id, Notification.is_read == False)
            .order_by(Notification.created_at.desc())
        )
        return list(self._session.execute(stmt).scalars().all())

    def mark_all_read(self, user_id: int):
        stmt = (
            update(Notification)
            .where(Notification.user_id == user_id, Notification.is_read == False)
            .values(is_read=True)
        )
        self._session.execute(stmt)
        self._session.flush()
