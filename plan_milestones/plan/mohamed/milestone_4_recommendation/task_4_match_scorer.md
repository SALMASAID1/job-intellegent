# Milestone 4 · Task 4 — MatchScorer

**Owner:** Mohamed  
**Phase:** Phase 4 — Recommendation Engine  
**Branch:** `mohamed`  
**Week(s):** W7

---

## 🎯 Objective

Combine semantic similarity, skill overlap, and location preference into a weighted multi-criteria match score.

---

## ✅ Prerequisites

- Tasks 1-3 complete
- Job data available with `skills` and `location` fields

---

## 🛠️ Step-by-Step Implementation

### 1. `recommendation/scoring/match_scorer.py`
```python
from dataclasses import dataclass, field
from typing import List, Dict

@dataclass
class ScoringWeights:
    semantic: float = 0.60
    skills: float = 0.30
    location: float = 0.10

class MatchScorer:
    """Computes a weighted match score between a profile and a job."""

    def __init__(self, weights: ScoringWeights | None = None):
        self._w = weights or ScoringWeights()

    def score(self, profile: Dict, job: Dict,
              semantic_similarity: float = 0.0) -> float:
        skill_score    = self._skill_overlap(profile, job)
        location_score = self._location_match(profile, job)
        total = (
            self._w.semantic  * semantic_similarity +
            self._w.skills    * skill_score +
            self._w.location  * location_score
        )
        return round(min(total, 1.0), 4)

    def _skill_overlap(self, profile: Dict, job: Dict) -> float:
        p_skills = set(s.lower() for s in profile.get("skills", []))
        j_skills = set(s.lower() for s in job.get("skills", []))
        if not p_skills or not j_skills:
            return 0.0
        return len(p_skills & j_skills) / len(p_skills | j_skills)

    def _location_match(self, profile: Dict, job: Dict) -> float:
        p_loc = profile.get("location", "").lower()
        j_loc = job.get("location", "").lower()
        if not p_loc or not j_loc:
            return 0.5
        return 1.0 if p_loc in j_loc or j_loc in p_loc else 0.0
```

### 2. Unit test
```bash
pytest tests/unit/test_recommendation.py::TestMatchScorer -v
```

---

## 🔀 Git Commands

```bash
# Start work
git checkout mohamed
git pull origin mohamed
git pull origin main

git add recommendation/scoring/match_scorer.py
git commit -m "feat(ml): MatchScorer with semantic + skill + location weighted scoring"


# Push & open PR if milestone complete
git push origin mohamed
```

---

## ✔️ Done Criteria

- [ ] Score is always in [0, 1]
- [ ] Weights sum to 1.0 (validated in `__post_init__`)
- [ ] Perfect skill overlap + same location + cosine=1 → score ≈ 1.0
- [ ] Unit tests cover edge cases (empty skills, no location)

---

## 📝 Notes

The weights are configurable — expose them as env variables for easy tuning.
