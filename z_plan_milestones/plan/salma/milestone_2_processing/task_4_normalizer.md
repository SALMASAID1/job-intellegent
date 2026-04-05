# Milestone 2 · Task 4 — JobNormalizer

**Owner:** Salma  
**Phase:** Phase 2 — Processing & Cleaning  
**Branch:** `salma`  
**Week(s):** W7

---

## 🎯 Objective

Normalise job titles (map variants to canonical form) and location names (map to INSEE codes or standard city names).

---

## ✅ Prerequisites

- Task 1 complete
- Mapping JSON files in `data/mappings/`

---

## 🛠️ Step-by-Step Implementation

### 1. Create mapping files
`data/mappings/titles.json`:
```json
{
  "Data Eng.": "Data Engineer",
  "Ingenieur Data": "Data Engineer",
  "data scientist junior": "Data Scientist",
  "ML Engineer": "Machine Learning Engineer"
}
```

`data/mappings/locations.json`:
```json
{
  "Paris 8": "Paris",
  "Paris 75": "Paris",
  "Lyon 69": "Lyon",
  "Ile-de-France": "Paris"
}
```

### 2. `processing/normalizer.py`
```python
import json, re
import pandas as pd
from processing.base_processor import BaseProcessor

class JobNormalizer(BaseProcessor):
    def __init__(self,
                 titles_path: str = "data/mappings/titles.json",
                 locations_path: str = "data/mappings/locations.json"):
        with open(titles_path) as f:
            self._titles = json.load(f)
        with open(locations_path) as f:
            self._locations = json.load(f)

    def process(self, df: pd.DataFrame) -> pd.DataFrame:
        df["title"]    = df["title"].apply(self._normalize_title)
        df["location"] = df["location"].apply(self._normalize_location)
        return df

    def _normalize_title(self, title: str) -> str:
        t = title.strip().lower()
        for variant, canonical in self._titles.items():
            if variant.lower() in t:
                return canonical
        return title.title()

    def _normalize_location(self, loc: str) -> str:
        loc = loc.strip()
        return self._locations.get(loc, loc)
```

---

## 🔀 Git Commands

```bash
# Start work
git checkout salma
git pull origin salma
git pull origin main

git add processing/normalizer.py data/mappings/
git commit -m "feat(processing): JobNormalizer with title and location mapping"


# Push & open PR if milestone complete
git push origin salma
```

---

## ✔️ Done Criteria

- [ ] Canonical job titles in mapping file
- [ ] City variants mapped to standard names
- [ ] Normalizer integrated into ProcessingPipeline
- [ ] Tests cover edge cases (unknown titles pass through unchanged)

---

## 📝 Notes

Build the mapping dicts progressively as you analyse the scraping output.
