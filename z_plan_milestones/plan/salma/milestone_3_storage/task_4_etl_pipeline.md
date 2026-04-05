# Milestone 3 · Task 4 — ETL Pipeline

**Owner:** Salma  
**Phase:** Phase 3 — Storage & Database  
**Branch:** `salma`  
**Week(s):** W11-W12

---

## 🎯 Objective

Implement the full Extract-Transform-Load pipeline as a single orchestrated class.

---

## ✅ Prerequisites

- Tasks 1-3 complete
- ProcessingPipeline from Phase 2 working
- Repositories from Task 2 working

---

## 🛠️ Step-by-Step Implementation

### 1. `database/etl/etl_pipeline.py`
```python
import json, logging
import pandas as pd
from pathlib import Path
from database.connection import SessionFactory
from database.repositories.job_repository import JobRepository
from database.models.job_offer import JobOffer
from processing.pipeline import ProcessingPipeline
from processing.cleaner import DataCleaner
from processing.skill_extractor import SkillExtractor
from processing.normalizer import JobNormalizer
from validators.data_quality import validate_jobs

logger = logging.getLogger(__name__)

class ETLPipeline:
    def __init__(self, data_dir: str = "data/"):
        self._data_dir = Path(data_dir)
        self._pipeline = ProcessingPipeline([
            DataCleaner(),
            SkillExtractor(),
            JobNormalizer(),
        ])

    def run(self, source: str | None = None) -> int:
        df = self._extract(source)
        df = self._transform(df)
        return self._load(df)

    def _extract(self, source: str | None) -> pd.DataFrame:
        files = list(self._data_dir.glob("*.json"))
        if source:
            files = [f for f in files if source in f.name]
        dfs = []
        for f in files:
            with open(f) as fp:
                dfs.append(pd.DataFrame(json.load(fp)))
        return pd.concat(dfs, ignore_index=True) if dfs else pd.DataFrame()

    def _transform(self, df: pd.DataFrame) -> pd.DataFrame:
        df = self._pipeline.run(df)
        if not validate_jobs(df):
            raise ValueError("Validation failed")
        return df

    def _load(self, df: pd.DataFrame) -> int:
        session = SessionFactory.get_session()
        repo = JobRepository(session)
        count = 0
        with session.begin():
            for _, row in df.iterrows():
                job = JobOffer(**row.to_dict())
                repo.upsert(job)
                count += 1
        logger.info(f"Loaded {count} jobs into database")
        return count


if __name__ == "__main__":
    etl = ETLPipeline()
    total = etl.run()
    print(f"ETL complete: {total} records loaded")
```

### 2. Run full ETL
```bash
python -m database.etl.etl_pipeline
# Or with source filter:
python -c "from database.etl.etl_pipeline import ETLPipeline; ETLPipeline().run('google_jobs')"
```

---

## 🔀 Git Commands

```bash
# Start work
git checkout salma
git pull origin salma
git pull origin main

git add database/etl/etl_pipeline.py
git commit -m "feat(db): full ETL pipeline extract-transform-load with validation"
git push origin salma


# Push & open PR if milestone complete
git push origin salma
```

---

## ✔️ Done Criteria

- [ ] ETL runs end-to-end without errors
- [ ] Records visible in PostgreSQL after run
- [ ] Duplicate records handled by upsert
- [ ] Validation gate prevents bad data from loading

---

## 📝 Notes

Run `python -m database.etl.etl_pipeline` as a smoke test after each scraping session.
