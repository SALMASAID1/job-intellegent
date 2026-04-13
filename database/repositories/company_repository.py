"""
Company Repository — Data access layer for Company entities.

Provides get_or_create for idempotent company insertion during ETL.
"""

import logging
from typing import Optional
from sqlalchemy import select
from sqlalchemy.orm import Session
from database.base_repository import BaseRepository
from database.models.company import Company

logger = logging.getLogger(__name__)


class CompanyRepository(BaseRepository[Company]):
    """Repository for Company CRUD operations."""

    def __init__(self, session: Session):
        super().__init__(session, Company)

    def get_by_name(self, name: str) -> Optional[Company]:
        """Find a company by its unique name."""
        stmt = select(Company).where(Company.name == name)
        return self._session.execute(stmt).scalar_one_or_none()

    def get_or_create(self, name: str) -> Company:
        """
        Get existing company or create a new one.
        
        Idempotent: safe to call multiple times with the same name.
        
        Args:
            name: Company name
            
        Returns:
            The existing or newly created Company
        """
        if not name or name.strip() == "":
            name = "Confidentiel"

        name = name.strip()
        company = self.get_by_name(name)
        if company is None:
            company = Company(name=name)
            self.add(company)
            logger.debug(f"Created new company: {name}")
        return company
