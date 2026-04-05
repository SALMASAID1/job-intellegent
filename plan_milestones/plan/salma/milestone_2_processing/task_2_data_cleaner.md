# Milestone 2 · Task 2 — DataCleaner

**Owner:** Salma  
**Phase:** Phase 2 — Processing & Cleaning  
**Branch:** `salma`  
**Week(s):** W5-W6

---

## 🎯 Objective

Implement DataCleaner that removes duplicates, handles missing values, and drops invalid records.

---

## ✅ Prerequisites

- Task 1 complete (BaseProcessor)
- Raw scraped data loaded as DataFrame

---

## 🛠️ Step-by-Step Implementation

### 1. `processing/cleaner.py`
```python
import pandas as pd
from processing.base_processor import BaseProcessor

class DataCleaner(BaseProcessor):
    """Cleans raw scraped job data."""

    REQUIRED_FIELDS = ["title", "company", "source"]

    def process(self, df: pd.DataFrame) -> pd.DataFrame:
        df = self._drop_missing_required(df)
        df = self._remove_duplicates(df)
        df = self._clean_text_fields(df)
        return df

    def _drop_missing_required(self, df: pd.DataFrame) -> pd.DataFrame:
        return df.dropna(subset=self.REQUIRED_FIELDS)

    def _remove_duplicates(self, df: pd.DataFrame) -> pd.DataFrame:
        return df.drop_duplicates(
            subset=["title", "company", "location"],
            keep="first"
        )

    def _clean_text_fields(self, df: pd.DataFrame) -> pd.DataFrame:
        text_cols = df.select_dtypes(include="object").columns
        for col in text_cols:
            df[col] = df[col].str.strip().str.replace(r"\s+", " ", regex=True)
        return df
```

### 2. Unit test
```bash
pytest tests/unit/test_processing.py::TestDataCleaner -v
```

---

## 🔀 Git Commands

```bash
# Start work
git checkout salma
git pull origin salma
git pull origin main

git add processing/cleaner.py tests/unit/test_processing.py
git commit -m "feat(processing): DataCleaner with dedup and text normalisation"


# Push & open PR if milestone complete
git push origin salma
```

---

## ✔️ Done Criteria

- [ ] Duplicates removed by (title, company, location)
- [ ] Records with missing title/company dropped
- [ ] All text fields stripped and whitespace normalised
- [ ] Unit tests pass

---

## 📝 Notes

Log the number of rows removed at each cleaning step for traceability.
