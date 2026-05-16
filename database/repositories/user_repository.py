"""UserRepository.

Provides lookup helpers for the optional authentication feature.
"""

from __future__ import annotations

from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from database.base_repository import BaseRepository
from database.models.user import User


class UserRepository(BaseRepository[User]):
    def __init__(self, session: Session):
        super().__init__(session, User)

    def get_by_email(self, email: str) -> Optional[User]:
        stmt = select(User).where(User.email == email)
        return self._session.execute(stmt).scalar_one_or_none()
