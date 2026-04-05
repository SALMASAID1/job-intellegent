# Milestone 2 · Task 5 — Data Validation (Great Expectations)

**Owner:** Salma  
**Phase:** Phase 2 — Processing & Cleaning  
**Branch:** `salma`  
**Week(s):** W8

---

## 🎯 Objective

Define a Great Expectations suite to validate that processed data meets quality standards before loading into PostgreSQL.

---

## ✅ Prerequisites

- `pip install great_expectations==0.18.*`
- Processing pipeline producing clean DataFrames

---

## 🛠️ Step-by-Step Implementation

### 1. Initialise GE project
```bash
great_expectations init
# Creates great_expectations/ directory
```

### 2. Define expectation suite programmatically
```python
# validators/data_quality.py
import great_expectations as ge
import pandas as pd

def validate_jobs(df: pd.DataFrame) -> bool:
    gdf = ge.from_pandas(df)

    results = gdf.validate(expectation_suite=_build_suite(gdf))
    return results["success"]

def _build_suite(gdf):
    gdf.expect_column_to_exist("title")
    gdf.expect_column_to_exist("company")
    gdf.expect_column_values_to_not_be_null("title")
    gdf.expect_column_values_to_not_be_null("source")
    gdf.expect_column_values_to_be_in_set(
        "source", ["google_jobs", "france_travail", "indeed", "linkedin"]
    )
    gdf.expect_column_value_lengths_to_be_between("title", min_value=3, max_value=200)
    return gdf.get_expectation_suite()
```

### 3. Run validation in ETL
```python
from validators.data_quality import validate_jobs
if not validate_jobs(clean_df):
    raise ValueError("Data quality check failed — aborting ETL load")
```

---

## 🔀 Git Commands

```bash
# Start work
git checkout salma
git pull origin salma
git pull origin main

git add validators/data_quality.py
git commit -m "feat(processing): Great Expectations validation suite"
git push origin salma


# Push & open PR if milestone complete
git push origin salma
```

---

## ✔️ Done Criteria

- [ ] Expectations cover: not null, valid source, title length
- [ ] `validate_jobs()` returns True on clean data
- [ ] ETL aborts on validation failure

---

## 📝 Notes

Save validation results as JSON to `great_expectations/uncommitted/validations/` for auditing.
