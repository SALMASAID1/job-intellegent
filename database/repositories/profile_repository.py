"""Profile Repository.

Handles CRUD operations for UserProfile, UserTimeline, UserEducation, UserSocialLink, and Resume.
"""

from typing import Optional, List

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from database.base_repository import BaseRepository
from database.models.user_profile import UserProfile
from database.models.user_timeline import UserTimeline
from database.models.user_education import UserEducation
from database.models.user_social_link import UserSocialLink
from database.models.resume import Resume


class ProfileRepository(BaseRepository[UserProfile]):
    def __init__(self, session: Session):
        super().__init__(session, UserProfile)

    def get_by_user_id(self, user_id: int) -> Optional[UserProfile]:
        """Get profile for a specific user, loading related data eagerly."""
        stmt = (
            select(UserProfile)
            .where(UserProfile.user_id == user_id)
            .options(
                selectinload(UserProfile.timeline_entries),
                selectinload(UserProfile.education_entries),
                selectinload(UserProfile.social_links)
            )
        )
        return self._session.execute(stmt).scalar_one_or_none()

    def upsert_profile(self, user_id: int, **profile_data) -> UserProfile:
        """Update or create a profile for a user, including timeline and education."""
        timeline_data = profile_data.pop("timeline", [])
        education_data = profile_data.pop("education", [])
        
        profile = self.get_by_user_id(user_id)
        if not profile:
            profile = UserProfile(user_id=user_id, **profile_data)
            self._session.add(profile)
            self._session.flush()
        else:
            for key, value in profile_data.items():
                if hasattr(profile, key):
                    setattr(profile, key, value)
            self._session.flush()

        # Sync Timeline
        if timeline_data is not None:
            # Simple approach: clear and recreate
            from database.models.user_timeline import UserTimeline
            self._session.query(UserTimeline).filter(UserTimeline.user_profile_id == profile.id).delete()
            for entry in timeline_data:
                new_entry = UserTimeline(
                    user_profile_id=profile.id,
                    title=entry.get("title"),
                    company=entry.get("company"),
                    period=entry.get("period"),
                    description=entry.get("description")
                )
                self._session.add(new_entry)

        # Sync Education
        if education_data is not None:
            from database.models.user_education import UserEducation
            self._session.query(UserEducation).filter(UserEducation.user_profile_id == profile.id).delete()
            for edu in education_data:
                new_edu = UserEducation(
                    user_profile_id=profile.id,
                    degree=edu.get("degree"),
                    school=edu.get("school"),
                    year=edu.get("year")
                )
                self._session.add(new_edu)

        self._session.flush()
        return profile


class ResumeRepository(BaseRepository[Resume]):
    def __init__(self, session: Session):
        super().__init__(session, Resume)

    def get_latest_for_user(self, user_id: int) -> Optional[Resume]:
        stmt = (
            select(Resume)
            .where(Resume.user_id == user_id)
            .order_by(Resume.uploaded_at.desc())
            .limit(1)
        )
        return self._session.execute(stmt).scalar_one_or_none()
