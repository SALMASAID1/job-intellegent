"""
ETL Pipeline — Standalone Extract-Transform-Load for batch processing.

This is the BACKUP path for batch re-processing. The primary data flow
uses the Scrapy PostgresPipeline (scraping/pipelines.py) which processes
items in-flight.

Usage:
    python -m database.etl.etl_pipeline                    # Process all sources
    python -m database.etl.etl_pipeline --source google    # Process one source
"""

import json
import logging
import argparse
from pathlib import Path

import pandas as pd
from database.connection import SessionFactory
from database.repositories.job_repository import JobRepository
from database.repositories.company_repository import CompanyRepository
from processing.pipeline import ProcessingPipeline
from processing.cleaner import DataCleaner
from processing.skill_extractor import SkillExtractor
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

            for _, row in df.iterrows():
                try:
                    row_dict = row.to_dict()

                    # Resolve company → get_or_create
                    company_name = row_dict.pop("company", "Confidentiel")
                    company = company_repo.get_or_create(company_name)

                    # Build job data dict
                    job_data = {
                        "job_id": row_dict.get("job_id", ""),
                        "title": row_dict.get("title", ""),
                        "company_id": company.id,
                        "location": row_dict.get("location"),
                        "description": row_dict.get("description"),
                        "salary": row_dict.get("salary"),
                        "contract_type": row_dict.get("contract_type"),
                        "posted_date": row_dict.get("posted_date"),
                        "source": row_dict.get("source", "unknown"),
                        "url": row_dict.get("url"),
                        "skills": row_dict.get("skills", []),
                    }

                    job_repo.upsert(job_data)
                    count += 1

                except Exception as e:
                    logger.error(f"Failed to load row: {e}")

        return count


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Job Intelligent ETL Pipeline")
    parser.add_argument("--source", type=str, default=None, help="Filter by source name")
    parser.add_argument("--data-dir", type=str, default="data/raw", help="Data directory")
    args = parser.parse_args()

    etl = ETLPipeline(data_dir=args.data_dir)
    total = etl.run(source=args.source)
    print(f"\n✅ ETL complete: {total} records loaded")
