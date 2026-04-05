# Milestone 6 · Task 1 — Unit Tests (pytest)

**Owner:** Mohamed  
**Phase:** Phase 6 — Testing & Deployment  
**Branch:** `mohamed`  
**Week(s):** W11

---

## 🎯 Objective

Write comprehensive unit tests for all critical components with at least 80% coverage.

---

## ✅ Prerequisites

- `pip install pytest==7.4.* pytest-cov httpx`
- `pytest.ini` configured
- All modules implemented

---

## 🛠️ Step-by-Step Implementation

### 1. `tests/unit/test_recommendation.py`
```python
import numpy as np
import pytest
from recommendation.scoring.match_scorer import MatchScorer, ScoringWeights
from recommendation.search.faiss_index import FAISSIndex

class TestMatchScorer:
    def setup_method(self):
        self.scorer = MatchScorer()

    def test_perfect_match(self):
        profile = {"skills": ["Python", "SQL"], "location": "Paris"}
        job     = {"skills": ["Python", "SQL"], "location": "Paris"}
        score = self.scorer.score(profile, job, semantic_similarity=1.0)
        assert score == 1.0

    def test_no_skill_overlap(self):
        profile = {"skills": ["Python"], "location": "Paris"}
        job     = {"skills": ["Java"],   "location": "Paris"}
        score = self.scorer.score(profile, job, semantic_similarity=0.0)
        assert score < 0.2

    def test_score_range(self):
        score = self.scorer.score({}, {}, 0.5)
        assert 0.0 <= score <= 1.0

class TestFAISSIndex:
    def test_build_and_search(self):
        idx = FAISSIndex(dimension=4)
        vecs = np.random.rand(10, 4).astype("float32")
        vecs /= np.linalg.norm(vecs, axis=1, keepdims=True)
        idx.build(vecs)
        scores, indices = idx.search(vecs[0], k=3)
        assert len(scores) == 3
        assert indices[0] == 0    # most similar to itself
```

### 2. `tests/unit/test_api.py`
```python
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock
from api.main import create_app

client = TestClient(create_app())

def test_recommend_endpoint():
    with patch("api.dependencies.get_search") as mock_search:
        mock_search.return_value.search.return_value = []
        resp = client.post("/api/v1/recommend",
                           json={"skills": ["Python"], "location": "Paris"})
        assert resp.status_code == 200
        assert "jobs" in resp.json()
```

### 3. Run with coverage
```bash
pytest tests/unit/ -v --cov=. --cov-report=html --cov-report=term-missing
```

---

## 🔀 Git Commands

```bash
# Start work
git checkout mohamed
git pull origin mohamed
git pull origin main

git add tests/unit/ tests/conftest.py
git commit -m "test(unit): complete unit test suite for ML, API, and processing"


# Push & open PR if milestone complete
git push origin mohamed
```

---

## ✔️ Done Criteria

- [ ] All tests pass
- [ ] Coverage >= 80% for recommendation and api modules
- [ ] No warnings about deprecated imports
- [ ] CI pipeline (if configured) goes green

---

## 📝 Notes

Use `pytest.ini` with `testpaths = tests` and `addopts = -ra -q` for clean output.
