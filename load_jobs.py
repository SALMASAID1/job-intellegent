"""
Standalone job loader - no pandas dependency.
Reads JSON files and inserts them directly into PostgreSQL.
"""
import hashlib
import json
import logging
import os
import sys
from pathlib import Path

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(message)s")
logger = logging.getLogger(__name__)

# Add /app to path when running inside the container
sys.path.insert(0, "/app")
sys.path.insert(0, str(Path(__file__).resolve().parent))

from database.connection import SessionFactory
from database.repositories.job_repository import JobRepository
from database.repositories.company_repository import CompanyRepository


def make_job_id(url: str, title: str, company: str) -> str:
    if url:
        return hashlib.sha256(url.encode()).hexdigest()
    key = f"{title}{company}"
    return hashlib.sha256(key.encode()).hexdigest()


def load_json_files(data_dir: str = "data/raw"):
    data_path = Path(data_dir)
    files = list(data_path.rglob("*.json"))
    logger.info(f"Found {len(files)} JSON files")

    all_records = []
    for f in files:
        try:
            with open(f, encoding="utf-8") as fp:
                data = json.load(fp)
            if isinstance(data, list):
                records = data
            elif isinstance(data, dict) and "value" in data:
                # France Travail API wraps results in {"value": [...]}
                records = data["value"] if isinstance(data["value"], list) else [data]
            else:
                records = [data]
            logger.info(f"  {f.name}: {len(records)} records")
            all_records.extend(records)
        except Exception as e:
            logger.error(f"  Failed to load {f.name}: {e}")

    return all_records


def load_to_db(records):
    seen_ids = set()
    inserted = 0
    skipped = 0

    with SessionFactory.session_scope() as session:
        job_repo = JobRepository(session)
        company_repo = CompanyRepository(session)

        for record in records:
            try:
                title = (record.get("title") or "").strip()
                company_name = (record.get("company") or "Confidentiel").strip()
                url = (record.get("url") or "").strip()
                description = record.get("description") or ""
                location = record.get("location")
                salary = record.get("salary")
                contract_type = record.get("contract_type")
                posted_date = record.get("posted_date")
                source = record.get("source", "unknown")
                skills = record.get("skills") or record.get("skills_raw") or []

                job_id = make_job_id(url, title, company_name)

                if job_id in seen_ids:
                    skipped += 1
                    continue
                seen_ids.add(job_id)

                company = company_repo.get_or_create(company_name)

                job_data = {
                    "job_id": job_id,
                    "title": title,
                    "company_id": company.id,
                    "location": location,
                    "description": description,
                    "salary": str(salary) if salary else None,
                    "salary_min": None,
                    "salary_max": None,
                    "contract_type": contract_type,
                    "posted_date": posted_date,
                    "source": source,
                    "url": url or None,
                    "skills": list(skills) if skills else [],
                }

                job_repo.upsert(job_data)
                inserted += 1

            except Exception as e:
                logger.error(f"Failed to insert record '{record.get('title')}': {e}")

    return inserted, skipped


if __name__ == "__main__":
    data_dir = sys.argv[1] if len(sys.argv) > 1 else "data/raw"
    logger.info(f"Loading jobs from: {data_dir}")

    records = load_json_files(data_dir)
    logger.info(f"Total records read: {len(records)}")

    inserted, skipped = load_to_db(records)
    logger.info(f"Done: {inserted} inserted, {skipped} duplicates skipped")
    print(f"\n✅ Loaded {inserted} job offers into the database")
