"""
ETL DAG — Runs batch re-processing and embedding generation after scraping.

Schedule: Every day at 08:00 UTC (2 hours after scraping DAG)
Strategy:
    1. Wait for scraped data (file sensor)
    2. Run batch ETL pipeline (backup processing for any missed items)
    3. Rebuild FAISS embeddings index

Note: The primary data flow is through Scrapy's PostgresPipeline (in-flight).
This DAG handles: backfill, re-processing, and embedding index rebuilds.
"""

from airflow import DAG
from airflow.operators.bash import BashOperator
from airflow.operators.python import PythonOperator
from airflow.sensors.external_task import ExternalTaskSensor
from datetime import datetime, timedelta

default_args = {
    "owner": "job-intelligent",
    "retries": 1,
    "retry_delay": timedelta(minutes=10),
    "execution_timeout": timedelta(hours=3),
}

with DAG(
    dag_id="etl_dag",
    default_args=default_args,
    description="Batch ETL re-processing and embedding generation",
    start_date=datetime(2025, 1, 1),
    schedule_interval="0 8 * * *",  # Daily at 08:00 UTC
    catchup=False,
    tags=["etl", "processing", "embeddings"],
    max_active_runs=1,
) as dag:

    # ── Wait for scraping to finish ──
    wait_for_scraping = ExternalTaskSensor(
        task_id="wait_for_scraping",
        external_dag_id="scraping_dag",
        external_task_id="notify_scraping_complete",
        timeout=7200,  # 2 hour timeout
        poke_interval=120,  # Check every 2 minutes
        mode="reschedule",  # Don't hold a worker slot while waiting
    )

    # ── Batch ETL (backup processing) ──
    run_etl = BashOperator(
        task_id="run_etl_pipeline",
        bash_command="cd /opt/airflow && python -m database.etl.etl_pipeline 2>&1",
    )

    # ── Rebuild FAISS Embeddings Index ──
    rebuild_embeddings = BashOperator(
        task_id="rebuild_faiss_index",
        bash_command=(
            "cd /opt/airflow && python -c \""
            "from recommendation.embeddings.embedding_generator import EmbeddingGenerator; "
            "gen = EmbeddingGenerator(); "
            "gen.generate_and_save()"
            "\" 2>&1"
        ),
    )

    # ── Completion logging ──
    def _log_etl_complete(**context):
        import logging
        logger = logging.getLogger(__name__)
        logger.info(
            f"ETL + Embedding rebuild completed for: "
            f"{context['execution_date']}"
        )

    notify_etl_complete = PythonOperator(
        task_id="notify_etl_complete",
        python_callable=_log_etl_complete,
    )

    # ── Task Dependencies ──
    wait_for_scraping >> run_etl >> rebuild_embeddings >> notify_etl_complete
