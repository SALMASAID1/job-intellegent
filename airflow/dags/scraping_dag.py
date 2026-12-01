"""
Scraping DAG — Orchestrates all job spiders on a daily schedule.

Schedule: Every day at 06:00 UTC
Strategy: All 4 spiders run in parallel, followed by notification task.

Note: Spiders write to PostgreSQL via the in-flight PostgresPipeline.
JSON FEEDS output is a backup only.
"""

from airflow import DAG
from airflow.operators.bash import BashOperator
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta

default_args = {
    "owner": "stage-radar",
    "retries": 2,
    "retry_delay": timedelta(minutes=5),
    "execution_timeout": timedelta(hours=2),
}

with DAG(
    dag_id="scraping_dag",
    default_args=default_args,
    description="Orchestrates all job scraping spiders",
    start_date=datetime(2025, 1, 1),
    schedule_interval="0 6 * * *",  # Daily at 06:00 UTC
    catchup=False,
    tags=["scraping", "data-acquisition"],
    max_active_runs=1,
) as dag:

    def _crawl_command(spider: str) -> str:
        """Run a spider and make an empty feed fail the Airflow task.

        Scrapy exits with code 0 when an API rejects credentials or a page has
        no extractable items.  That behaviour hid both source failures from
        Airflow.  A per-run feed lets the ETL DAG consume the raw records and
        gives Airflow a non-zero exit status when nothing was produced.
        """
        return (
            "set -euo pipefail; "
            f"output_dir='data/raw/{spider}'; "
            "mkdir -p \"$output_dir\"; "
            "marker=$(mktemp); "
            "trap 'rm -f \"$marker\"' EXIT; "
            "touch \"$marker\"; "
            f"scrapy crawl {spider} 2>&1; "
            "find \"$output_dir\" -type f -newer \"$marker\" -size +2c "
            "-print -quit | grep -q ."
        )

    # ── Spider Tasks (parallel) ──
    france_travail_task = BashOperator(
        task_id="crawl_france_travail",
        bash_command="cd /opt/airflow && " + _crawl_command("france_travail"),
    )

    google_jobs_task = BashOperator(
        task_id="crawl_google_jobs",
        bash_command="cd /opt/airflow && scrapy crawl google_jobs 2>&1",
    )

    indeed_task = BashOperator(
        task_id="crawl_indeed",
        bash_command="cd /opt/airflow && " + _crawl_command("indeed"),
    )

    linkedin_task = BashOperator(
        task_id="crawl_linkedin",
        bash_command="cd /opt/airflow && scrapy crawl linkedin 2>&1",
    )

    # ── Completion notification ──
    def _log_completion(**context):
        """Log scraping completion for monitoring."""
        import logging
        logger = logging.getLogger(__name__)
        logger.info(
            f"All spiders completed for execution: "
            f"{context['execution_date']}"
        )

    notify_complete = PythonOperator(
        task_id="notify_scraping_complete",
        python_callable=_log_completion,
    )

    # ── Task Dependencies ──
    # All spiders run in parallel, then notify
    [france_travail_task, google_jobs_task, indeed_task, linkedin_task] >> notify_complete
