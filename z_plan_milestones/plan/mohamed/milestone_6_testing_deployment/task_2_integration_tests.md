# Milestone 6 · Task 2 — Integration Tests

**Owner:** Mohamed  
**Phase:** Phase 6 — Testing & Deployment  
**Branch:** `mohamed`  
**Week(s):** W11-W12

---

## 🎯 Objective

Validate the full pipeline end-to-end: scrape → process → store → recommend.

---

## ✅ Prerequisites

- All phases implemented
- Test database available (docker-compose.test.yml)
- `pip install pytest-asyncio`

---

## 🛠️ Step-by-Step Implementation

### 1. `tests/conftest.py`
```python
import pytest
from database.connection import SessionFactory
from database.models.base import Base

@pytest.fixture(scope="session")
def test_db():
    """Use a separate test database."""
    import os
    os.environ["DATABASE_URL"] = "postgresql://user:pass@localhost/job_test"
    engine = SessionFactory.get_engine()
    Base.metadata.create_all(engine)
    yield SessionFactory.get_session()
    Base.metadata.drop_all(engine)
```

### 2. `tests/integration/test_integration.py`
```python
import json
import pytest
from database.etl.etl_pipeline import ETLPipeline
from database.repositories.job_repository import JobRepository

def test_etl_loads_jobs(test_db, tmp_path):
    # Create fixture data
    jobs = [{"title": "Data Engineer", "company": "ACME",
              "location": "Paris", "source": "google_jobs"}]
    f = tmp_path / "jobs.json"
    f.write_text(json.dumps(jobs))

    etl = ETLPipeline(data_dir=str(tmp_path))
    count = etl.run()

    assert count == 1
    repo = JobRepository(test_db)
    results = repo.search_by_title("Data Engineer")
    assert len(results) >= 1

def test_full_recommendation_pipeline(test_db):
    from recommendation.embeddings.bert_encoder import BertEncoder
    enc = BertEncoder()
    vecs = enc.encode(["Data Engineer Python SQL"])
    assert vecs.shape == (1, 384)

def test_resume_to_recommendation_flow(tmp_path):
    """High-level integration: upload a resume -> parse -> recommend.

    Notes:
    - This requires the API to be running OR use TestClient.
    - If the recommendation index is not built, assert 503 and document the setup.
    """
    from fastapi.testclient import TestClient
    from api.main import create_app

    client = TestClient(create_app())

    p = tmp_path / "resume.txt"
    p.write_text("Data Engineer\nSkills: Python, SQL", encoding="utf-8")

    with p.open("rb") as f:
        parse = client.post("/api/v1/resume/parse", files={"file": ("resume.txt", f, "text/plain")})
    assert parse.status_code == 200
    profile = parse.json()

    rec = client.post("/api/v1/recommend", json=profile)
    assert rec.status_code in (200, 503)
```

### 3. Run
```bash
pytest tests/integration/ -v --timeout=60
```

---

## 🔀 Git Commands

```bash
# Start work
git checkout mohamed
git pull origin mohamed
git pull origin main

git add tests/integration/ tests/conftest.py
git commit -m "test(integration): end-to-end ETL and recommendation pipeline tests"


# Push & open PR if milestone complete
git push origin mohamed
```

---

## ✔️ Done Criteria

- [ ] ETL integration test loads real data into test DB
- [ ] Recommendation pipeline returns valid results
- [ ] Tests clean up after themselves (drop test DB)
- [ ] All integration tests < 60s

---

## 📝 Notes

Run integration tests with `docker-compose -f docker-compose.test.yml up -d` first.
