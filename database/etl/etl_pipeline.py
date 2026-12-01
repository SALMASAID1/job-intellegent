"""
ETL Pipeline — Standalone Extract-Transform-Load for batch processing.

This is the BACKUP path for batch re-processing. The primary data flow
uses the Scrapy PostgresPipeline (scraping/pipelines.py) which processes
items in-flight.

Usage:
    python -m database.etl.etl_pipeline                    # Process all sources
    python -m database.etl.etl_pipeline --source google    # Process one source
"""

import hashlib
import json
import logging
import argparse
from pathlib import Path

import pandas as pd
from database.connection import SessionFactory
from database.repositories.job_repository import JobRepository
from database.repositories.company_repository import CompanyRepository
from database.repositories.skill_repository import SkillRepository
from processing.pipeline import ProcessingPipeline
from processing.cleaner import DataCleaner
from processing.skill_extractor import SkillExtractor
from processing.salary_parser import SalaryParser
from processing.normalizer import JobNormalizer

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(name)s | %(message)s")


class ETLPipeline:
    """
    Standalone ETL pipeline for batch processing scraped JSON files.
    
    Flow: Read JSON → Clean → Extract Skills → Normalize → Upsert to Postgres
    """

    def __init__(self, data_dir: str = "data/raw"):
        self._data_dir = Path(data_dir)
        self._pipeline = ProcessingPipeline([
            DataCleaner(),
            SalaryParser(),
            SkillExtractor(),
            JobNormalizer(),
        ])

    def run(self, source: str = None) -> int:
        """
        Execute the full ETL pipeline.
        
        Args:
            source: Optional filter — only process files from this source
            
        Returns:
            Number of records loaded
        """
        logger.info("=" * 60)
        logger.info("ETL Pipeline — Starting")
        logger.info("=" * 60)

        df = self._extract(source)
        if df.empty:
            logger.warning("No data found to process")
            return 0

        df = self._transform(df)
        count = self._load(df)

        logger.info("=" * 60)
        logger.info(f"ETL Pipeline — Complete: {count} records loaded")
        logger.info("=" * 60)
        return count

    def _extract(self, source: str = None) -> pd.DataFrame:
        """Read all JSON files from data directory."""
        # Look recursively for JSON files
        files = list(self._data_dir.rglob("*.json"))

        if source:
            files = [f for f in files if source in f.name]

        logger.info(f"Found {len(files)} JSON files to process")

        dfs = []
        for f in files:
            try:
                with open(f, encoding="utf-8") as fp:
                    data = json.load(fp)
                    if isinstance(data, list):
                        dfs.append(pd.DataFrame(data))
                    else:
                        dfs.append(pd.DataFrame([data]))
                logger.info(f"  Loaded: {f.name}")
            except Exception as e:
                logger.error(f"  Failed to load {f.name}: {e}")

        if not dfs:
            return pd.DataFrame()

        return pd.concat(dfs, ignore_index=True)

    def _transform(self, df: pd.DataFrame) -> pd.DataFrame:
        """Run the NLP processing pipeline."""
        return self._pipeline.run(df)

    def _load(self, df: pd.DataFrame) -> int:
        """Upsert processed data into PostgreSQL."""
        count = 0
        with SessionFactory.session_scope() as session:
            job_repo = JobRepository(session)
            company_repo = CompanyRepository(session)
            skill_repo = SkillRepository(session)

            # Sync canonical skills reference table (for dashboards/analytics)
            self._sync_skills_reference(skill_repo)

            for _, row in df.iterrows():
                try:
                    row_dict = row.to_dict()

                    # Resolve company → get_or_create
                    company_name = row_dict.pop("company", "Confidentiel")
                    company = company_repo.get_or_create(company_name)

                    # Build job data dict
                    skills = row_dict.get("skills")
                    if not skills:
                        skills = row_dict.get("skills_raw") or []

                    # Generate job_id from URL (same logic as scraping/pipelines.py)
                    job_id = row_dict.get("job_id", "")
                    if not job_id:
                        url = row_dict.get("url", "")
                        if url:
                            job_id = hashlib.sha256(url.encode()).hexdigest()
                        else:
                            # Fallback: hash title + company
                            key = f"{row_dict.get('title', '')}{company_name}"
                            job_id = hashlib.sha256(key.encode()).hexdigest()

                    job_data = {
                        "job_id": job_id,
                        "title": row_dict.get("title", ""),
                        "company_id": company.id,
                        "location": row_dict.get("location"),
                        "description": row_dict.get("description"),
                        "salary": row_dict.get("salary"),
                        "salary_min": None if pd.isna(row_dict.get("salary_min")) else row_dict.get("salary_min"),
                        "salary_max": None if pd.isna(row_dict.get("salary_max")) else row_dict.get("salary_max"),
                        "contract_type": row_dict.get("contract_type"),
                        "posted_date": row_dict.get("posted_date"),
                        "source": row_dict.get("source", "unknown"),
                        "url": row_dict.get("url"),
                        "skills": skills,
                    }

                    job_repo.upsert(job_data)
                    count += 1

                except Exception as e:
                    logger.error(f"Failed to load row: {e}")

        return count

    @staticmethod
    def _sync_skills_reference(skill_repo: SkillRepository) -> None:
        """Populate the skills reference table from skills_patterns.jsonl."""
        try:
            patterns_path = (
                Path(__file__).resolve().parents[2]
                / "data"
                / "skills_patterns.jsonl"
            )
            if not patterns_path.exists():
                logger.warning(
                    f"Skills patterns file not found for sync: {patterns_path}. "
                    "Skipping skills table sync."
                )
                return

            skills_data = []
            with open(patterns_path, encoding="utf-8") as fp:
                for line in fp:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        skills_data.append(json.loads(line))
                    except json.JSONDecodeError:
                        logger.warning("Skipping invalid JSONL line in skills patterns")

            if not skills_data:
                logger.warning("No skills patterns loaded; skills table sync skipped")
                return

            skill_repo.sync_from_patterns(skills_data)

        except Exception as e:
            # Never fail the ETL because of reference-table sync
            logger.warning(f"Skills table sync failed: {e}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="StageRadar ETL Pipeline")
    parser.add_argument("--source", type=str, default=None, help="Filter by source name")
    parser.add_argument("--data-dir", type=str, default="data/raw", help="Data directory")
    args = parser.parse_args()

    etl = ETLPipeline(data_dir=args.data_dir)
    total = etl.run(source=args.source)
    print(f"\n ETL complete: {total} records loaded")
