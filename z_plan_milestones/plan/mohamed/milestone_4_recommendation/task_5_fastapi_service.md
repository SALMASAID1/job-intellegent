# Milestone 4 · Task 5 — FastAPI Recommendation Service

**Owner:** Mohamed  
**Phase:** Phase 4 — Recommendation Engine  
**Branch:** `mohamed`  
**Week(s):** W7-W8

---

## 🎯 Objective

Expose the recommendation engine as a REST API using FastAPI with dependency injection.

---

## ✅ Prerequisites

- Tasks 1-4 complete
- `pip install fastapi==0.109.* uvicorn==0.27.* pydantic==2.*`

---

## 🛠️ Step-by-Step Implementation

### 1. `api/schemas/models.py` (Pydantic v2)
```python
from pydantic import BaseModel, Field
from typing import List, Optional

class ProfileRequest(BaseModel):
    skills: List[str] = Field(..., example=["Python", "SQL", "Docker"])
    location: str = Field(default="", example="Paris")
    title_preference: str = Field(default="", example="Data Engineer")

class JobRecommendation(BaseModel):
    job_id: int
    title: str
    company: str
    location: str
    score: float
    skills: List[str]

class RecommendationResponse(BaseModel):
    query: ProfileRequest
    total: int
    jobs: List[JobRecommendation]
```

### 2. `api/dependencies.py`
```python
from database.connection import SessionFactory
from recommendation.embeddings.bert_encoder import BertEncoder
from recommendation.search.faiss_index import FAISSIndex
from recommendation.search.similarity_search import SimilaritySearch
import numpy as np

_encoder = BertEncoder()
_faiss = FAISSIndex()
_faiss.load("data/embeddings/faiss.index")
_job_ids = np.load("data/embeddings/job_ids.npy")
_search = SimilaritySearch(_faiss, _encoder, _job_ids)

def get_db():
    session = SessionFactory.get_session()
    try:
        yield session
    finally:
        session.close()

def get_search() -> SimilaritySearch:
    return _search
```

### 3. `api/routers/recommendations.py`
```python
from fastapi import APIRouter, Depends
from api.schemas.models import ProfileRequest, RecommendationResponse
from api.dependencies import get_db, get_search
from database.repositories.job_repository import JobRepository

router = APIRouter(prefix="/api/v1", tags=["recommendations"])

@router.post("/recommend", response_model=RecommendationResponse)
def recommend(profile: ProfileRequest,
              db=Depends(get_db),
              search=Depends(get_search)):
    query_text = f"{profile.title_preference} {' '.join(profile.skills)}"
    raw = search.search(query_text, k=20)
    repo = JobRepository(db)
    jobs = []
    for r in raw:
        job = repo.get(r["job_id"])
        if job:
            jobs.append({**job.__dict__, "score": r["score"]})
    return RecommendationResponse(query=profile, total=len(jobs), jobs=jobs)
```

### 4. `api/main.py`
```python
from fastapi import FastAPI
from api.routers import jobs, profiles, recommendations

def create_app() -> FastAPI:
    app = FastAPI(title="Job Intelligent API", version="1.0.0")
    app.include_router(recommendations.router)
    app.include_router(jobs.router)
    app.include_router(profiles.router)
    return app

app = create_app()
```

### 5. Start server
```bash
uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
# Test: http://localhost:8000/docs
```

---

## 🔀 Git Commands

```bash
# Start work
git checkout mohamed
git pull origin mohamed
git pull origin main

git add api/
git commit -m "feat(api): FastAPI recommendation service with DI and Pydantic v2 schemas"
git push origin mohamed


# Push & open PR if milestone complete
git push origin mohamed
```

---

## ✔️ Done Criteria

- [ ] `POST /api/v1/recommend` returns scored job list
- [ ] Swagger UI at `/docs` shows all endpoints
- [ ] DI correctly injects DB session and search engine
- [ ] Response time < 500ms for k=20

---

## 📝 Notes

Use `uvicorn api.main:app --reload` during development. Production: remove `--reload`.
