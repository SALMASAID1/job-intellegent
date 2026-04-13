"""
Base Repository — Abstract repository with common CRUD operations.

Follows the Repository Pattern to decouple database access from business logic.
All concrete repositories inherit from this base.
"""

import logging
from typing import TypeVar, Generic, Optional, List, Type
from sqlalchemy.orm import Session
from database.models.base import Base

logger = logging.getLogger(__name__)

T = TypeVar("T", bound=Base)


class BaseRepository(Generic[T]):
    """
    Generic repository providing common CRUD operations.
    
    Usage:
        class JobRepository(BaseRepository[JobOffer]):
            def __init__(self, session):
                super().__init__(session, JobOffer)
    """

    def __init__(self, session: Session, model: Type[T]):
        self._session = session
        self._model = model

    def get(self, id: int) -> Optional[T]:
        """Get entity by primary key."""
        return self._session.get(self._model, id)

    def get_all(self, limit: int = 100, offset: int = 0) -> List[T]:
        """Get all entities with pagination."""
        return (
            self._session.query(self._model)
            .limit(limit)
            .offset(offset)
            .all()
        )

    def add(self, entity: T) -> T:
        """Add a new entity."""
        self._session.add(entity)
        self._session.flush()
        return entity

    def add_all(self, entities: List[T]) -> List[T]:
        """Add multiple entities."""
        self._session.add_all(entities)
        self._session.flush()
        return entities

    def delete(self, entity: T) -> None:
        """Delete an entity."""
        self._session.delete(entity)
        self._session.flush()

    def count(self) -> int:
        """Count all entities."""
        return self._session.query(self._model).count()
