# Milestone 1 · Task 6 — Airflow DAGs

**Owner:** Salma  
**Phase:** Phase 1 — Data Collection  
**Branch:** `salma`  
**Week(s):** W4

---

## 🎯 Objective

Create two Airflow DAGs: one to orchestrate all spiders, one to trigger the ETL pipeline after scraping.

---

## ✅ Prerequisites

- `pip install apache-airflow==2.8.*`
- `airflow db init` run
- `AIRFLOW_HOME` set to `airflow/`

---

## 🛠️ Step-by-Step Implementation

### 1. `airflow/dags/scraping_dag.py`
```python
from airflow import DAG
from airflow.operators.bash import BashOperator
from datetime import datetime, timedelta

default_args = {
    "owner": "salma",
    "retries": 2,
    "retry_delay": timedelta(minutes=5),
}

with DAG(
    dag_id="scraping_dag",
    default_args=default_args,
    start_date=datetime(2025, 1, 1),
    schedule_interval="0 6 * * *",   # daily at 06:00
    catchup=False,
    tags=["scraping"],
) as dag:

    google_task = BashOperator(
        task_id="google_jobs",
        bash_command="cd /app && scrapy crawl google_jobs -o data/google_jobs.json",
    )
    france_travail_task = BashOperator(
        task_id="france_travail",
        bash_command="cd /app && python -m scraping.clients.france_travail_client",
    )
    indeed_task = BashOperator(
        task_id="indeed",
        bash_command="cd /app && scrapy crawl indeed -o data/indeed.json",
    )

    [google_task, france_travail_task, indeed_task]
```

### 2. `airflow/dags/etl_dag.py`
```python
from airflow import DAG
from airflow.operators.bash import BashOperator
from airflow.sensors.filesystem import FileSensor
from datetime import datetime

with DAG(
    dag_id="etl_dag",
    start_date=datetime(2025, 1, 1),
    schedule_interval="0 8 * * *",
    catchup=False,
    tags=["etl"],
) as dag:

    wait_for_data = FileSensor(
        task_id="wait_for_scraped_data",
        filepath="/app/data/google_jobs.json",
        poke_interval=60,
    )
    run_etl = BashOperator(
        task_id="run_etl_pipeline",
        bash_command="cd /app && python -m database.etl.etl_pipeline",
    )
    wait_for_data >> run_etl
```

### 3. Test DAGs
```bash
airflow dags test scraping_dag 2025-01-01
airflow dags test etl_dag 2025-01-01
```

---

## 🔀 Git Commands

```bash
# Start work
git checkout salma
git pull origin salma
git pull origin main

git add airflow/dags/
git commit -m "feat(airflow): scraping and ETL DAGs with daily schedule"
git push origin salma


# Push & open PR if milestone complete
git push origin salma
```

---

## ✔️ Done Criteria

- [ ] Both DAGs visible in Airflow UI without import errors
- [ ] scraping_dag triggers all 3 sources
- [ ] etl_dag runs after scraping completes

---

## 📝 Notes

Use `airflow standalone` for local development. For Docker, the docker-compose.yml handles Airflow.
