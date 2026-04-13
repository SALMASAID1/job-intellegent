"""
Skill Repository — Data access layer for Skill entities.

Manages the canonical skill reference table used for analytics and dashboards.
"""

import logging
from typing import Optional, List
from sqlalchemy import select
from sqlalchemy.orm import Session
from database.base_repository import BaseRepository
from database.models.skill import Skill

logger = logging.getLogger(__name__)


class SkillRepository(BaseRepository[Skill]):
    """Repository for Skill CRUD operations."""

    def __init__(self, session: Session):
        super().__init__(session, Skill)

    def get_by_name(self, name: str) -> Optional[Skill]:
        """Find a skill by its canonical name."""
        stmt = select(Skill).where(Skill.name == name.lower())
        return self._session.execute(stmt).scalar_one_or_none()

    def get_or_create(self, name: str, category: str = None) -> Skill:
        """
        Get existing skill or create a new one.
        
        Args:
            name: Skill name (stored lowercase)
            category: Optional NER category (DATA_SKILL, TOOL, ML_SKILL)
            
        Returns:
            The existing or newly created Skill
        """
        name = name.strip().lower()
        skill = self.get_by_name(name)
        if skill is None:
            skill = Skill(name=name, category=category)
            self.add(skill)
            logger.debug(f"Created new skill: {name} ({category})")
        return skill

    def get_by_category(self, category: str) -> List[Skill]:
        """Get all skills in a given category."""
        stmt = select(Skill).where(Skill.category == category).order_by(Skill.name)
        return list(self._session.execute(stmt).scalars().all())

    def sync_from_patterns(self, skills_data: List[dict]) -> int:
        """
        Bulk sync skills from EntityRuler patterns.
        
        Args:
            skills_data: List of dicts with 'label' and 'pattern' keys
            
        Returns:
            Number of newly created skills
        """
        created = 0
        for item in skills_data:
            name = item.get("pattern", "").lower()
            category = item.get("label")
            if name and not self.get_by_name(name):
                self.add(Skill(name=name, category=category))
                created += 1
        self._session.flush()
        logger.info(f"Skill sync: {created} new skills created")
        return created
