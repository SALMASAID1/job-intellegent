# Milestone 3 · Task 1 — SQLAlchemy Models

**Owner:** Salma  
**Phase:** Phase 3 — Storage & Database  
**Branch:** `salma`  
**Week(s):** W9

---

## 🎯 Objective

Define all SQLAlchemy 2.0 ORM models with a shared DeclarativeBase and timestamp mixin.

---

## ✅ Prerequisites

- `pip install sqlalchemy==2.0.* psycopg2-binary alembic`
- PostgreSQL running (or docker-compose up postgres)

---

## 🛠️ Step-by-Step Implementation

### 1. `database/models/base.py`
```python
from datetime import datetime
from sqlalchemy import DateTime, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

class Base(DeclarativeBase):
    pass

class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), onupdate=func.now(), nullable=True
    )
```

### 2. `database/models/job_offer.py`
```python
from sqlalchemy import String, Float, Text, ARRAY, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from database.models.base import Base, TimestampMixin

class JobOffer(Base, TimestampMixin):
    __tablename__ = "job_offers"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    company_id: Mapped[int] = mapped_column(ForeignKey("companies.id"))
    location: Mapped[str] = mapped_column(String(100), nullable=True)
    description: Mapped[str] = mapped_column(Text, nullable=True)
    salary_min: Mapped[float] = mapped_column(Float, nullable=True)
    salary_max: Mapped[float] = mapped_column(Float, nullable=True)
    source: Mapped[str] = mapped_column(String(50), nullable=False)
    url: Mapped[str] = mapped_column(String(500), nullable=True)
    skills: Mapped[list] = mapped_column(ARRAY(String), default=list)

    company = relationship("Company", back_populates="job_offers")
```

### 3. `database/connection.py`
```python
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from database.models.base import Base

class SessionFactory:
    _engine = None
    _SessionLocal = None

    @classmethod
    def get_engine(cls):
        if cls._engine is None:
            cls._engine = create_engine(
                os.environ["DATABASE_URL"],
                pool_size=10, max_overflow=20, pool_pre_ping=True
            )
        return cls._engine

    @classmethod
    def get_session(cls) -> Session:
        if cls._SessionLocal is None:
            cls._SessionLocal = sessionmaker(bind=cls.get_engine())
        return cls._SessionLocal()

    @classmethod
    def create_all_tables(cls):
        Base.metadata.create_all(cls.get_engine())
```

---

## 🔀 Git Commands

```bash
# Start work
git checkout salma
git pull origin salma
git pull origin main

git add database/models/ database/connection.py
git commit -m "feat(db): SQLAlchemy 2.0 ORM models with DeclarativeBase and SessionFactory"


# Push & open PR if milestone complete
git push origin salma
```

---

## ✔️ Done Criteria

- [ ] All 3 models (JobOffer, Company, Skill) defined
- [ ] TimestampMixin applied to all models
- [ ] `SessionFactory.create_all_tables()` creates tables without errors

---

## 📝 Notes

Use `mapped_column` and `Mapped` for modern SQLAlchemy 2.0 type annotations.
