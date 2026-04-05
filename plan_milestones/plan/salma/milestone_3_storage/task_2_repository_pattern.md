# Milestone 3 · Task 2 — Repository Pattern

**Owner:** Salma  
**Phase:** Phase 3 — Storage & Database  
**Branch:** `salma`  
**Week(s):** W9-W10

---

## 🎯 Objective

Implement the repository pattern to decouple database access from business logic.

---

## ✅ Prerequisites

- Task 1 complete (models defined)
- SQLAlchemy session available

---

## 🛠️ Step-by-Step Implementation

### 1. `database/base_repository.py`
```python
from abc import ABC, abstractmethod
from typing import TypeVar, Generic, List, Optional
from sqlalchemy.orm import Session

T = TypeVar("T")

class BaseRepository(ABC, Generic[T]):
    def __init__(self, session: Session):
        self._session = session

    def add(self, entity: T) -> T:
        self._session.add(entity)
        self._session.flush()
        return entity

    def get(self, id: int) -> Optional[T]:
        return self._session.get(self._model_class(), id)

    def get_all(self, limit: int = 100) -> List[T]:
        return self._session.query(self._model_class()).limit(limit).all()

    def delete(self, entity: T) -> None:
        self._session.delete(entity)

    @abstractmethod
    def _model_class(self):
        ...
```

### 2. `database/repositories/job_repository.py`
```python
from typing import List
from sqlalchemy import or_
from database.base_repository import BaseRepository
from database.models.job_offer import JobOffer

class JobRepository(BaseRepository[JobOffer]):
    def _model_class(self):
        return JobOffer

    def search_by_title(self, keyword: str) -> List[JobOffer]:
        return (self._session.query(JobOffer)
                .filter(JobOffer.title.ilike(f"%{keyword}%"))
                .all())

    def search_by_skills(self, skills: List[str]) -> List[JobOffer]:
        return (self._session.query(JobOffer)
                .filter(JobOffer.skills.overlap(skills))
                .all())

    def upsert(self, job: JobOffer) -> JobOffer:
        existing = (self._session.query(JobOffer)
                    .filter_by(url=job.url).first())
        if existing:
            for attr in ["title", "company_id", "location", "skills"]:
                setattr(existing, attr, getattr(job, attr))
            return existing
        return self.add(job)
```

---

## 🔀 Git Commands

```bash
# Start work
git checkout salma
git pull origin salma
git pull origin main

git add database/base_repository.py database/repositories/
git commit -m "feat(db): Generic Repository pattern with JobRepository, SkillRepository"


# Push & open PR if milestone complete
git push origin salma
```

---

## ✔️ Done Criteria

- [ ] `BaseRepository[T]` generic ABC implemented
- [ ] `JobRepository.upsert()` handles duplicates
- [ ] All repositories injectable via constructor

---

## 📝 Notes

Always commit/rollback sessions at the service layer, never inside repositories.
