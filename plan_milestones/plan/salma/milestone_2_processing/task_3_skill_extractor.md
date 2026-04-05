# Milestone 2 · Task 3 — SkillExtractor (spaCy NER)

**Owner:** Salma  
**Phase:** Phase 2 — Processing & Cleaning  
**Branch:** `salma`  
**Week(s):** W6-W7

---

## 🎯 Objective

Use spaCy's EntityRuler to extract technical skills (Python, SQL, Docker, etc.) from job descriptions.

---

## ✅ Prerequisites

- `pip install spacy==3.7.*`
- `python -m spacy download fr_core_news_md`
- Skill patterns file prepared

---

## 🛠️ Step-by-Step Implementation

### 1. Create skills pattern file `data/skills_patterns.jsonl`
```jsonl
{"label": "DATA_SKILL", "pattern": "Python"}
{"label": "DATA_SKILL", "pattern": "SQL"}
{"label": "DATA_SKILL", "pattern": "Apache Spark"}
{"label": "TOOL", "pattern": "Docker"}
{"label": "TOOL", "pattern": "Kubernetes"}
{"label": "TOOL", "pattern": "Power BI"}
{"label": "TOOL", "pattern": "Airflow"}
{"label": "ML_SKILL", "pattern": "machine learning"}
{"label": "ML_SKILL", "pattern": "deep learning"}
{"label": "ML_SKILL", "pattern": "NLP"}
```

### 2. `processing/skill_extractor.py`
```python
import spacy
import pandas as pd
from processing.base_processor import BaseProcessor

class SkillExtractor(BaseProcessor):
    def __init__(self, patterns_path: str = "data/skills_patterns.jsonl"):
        self._nlp = spacy.load("fr_core_news_md", disable=["parser", "ner"])
        ruler = self._nlp.add_pipe("entity_ruler")
        ruler.from_disk(patterns_path)

    def process(self, df: pd.DataFrame) -> pd.DataFrame:
        df["skills"] = df["description"].fillna("").apply(self._extract)
        return df

    def _extract(self, text: str) -> list:
        doc = self._nlp(text[:5000])   # limit for performance
        return list({ent.text.lower() for ent in doc.ents})
```

### 3. Test
```bash
pytest tests/unit/test_processing.py::TestSkillExtractor -v
```

---

## 🔀 Git Commands

```bash
# Start work
git checkout salma
git pull origin salma
git pull origin main

git add processing/skill_extractor.py data/skills_patterns.jsonl
git commit -m "feat(processing): spaCy SkillExtractor with EntityRuler patterns"


# Push & open PR if milestone complete
git push origin salma
```

---

## ✔️ Done Criteria

- [ ] Skills extracted from description column
- [ ] Entity labels: DATA_SKILL, TOOL, ML_SKILL
- [ ] At least 20 patterns in skills_patterns.jsonl
- [ ] Processing < 5 sec for 1000 rows

---

## 📝 Notes

Add more patterns iteratively based on what the scraped job descriptions contain.
