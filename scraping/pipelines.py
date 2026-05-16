# Define your item pipelines here
#
# Don't forget to add your pipeline to the ITEM_PIPELINES setting
# See: https://docs.scrapy.org/en/latest/topics/item-pipeline.html

"""
Scrapy Item Pipelines — In-flight data processing and persistence.

Pipeline chain (configured in settings.py via ITEM_PIPELINES priority):
    1. CleaningPipeline (100)  — Dedup, text normalisation
    2. NLPPipeline (200)       — Skill extraction via spaCy
    3. PostgresPipeline (300)   — Upsert to PostgreSQL

This replaces the standalone ETL script as the PRIMARY data flow.
Items flow: Spider → Clean → NLP → Postgres — no disk I/O required.
"""

import os
import logging
import hashlib

from itemadapter import ItemAdapter

from processing.salary_parser import parse_salary_range

logger = logging.getLogger(__name__)


class CleaningPipeline:
    """
    Pipeline step 1: Clean and validate each JobItem in-flight.
    
    - Ensures required fields are present
    - Strips whitespace from text fields
    - Generates job_id if not present
    """

    REQUIRED_FIELDS = ["title", "company", "source"]

    def process_item(self, item, spider):
        adapter = ItemAdapter(item)

        # Validate required fields
        for field in self.REQUIRED_FIELDS:
            value = adapter.get(field)
            if not value or str(value).strip() == "":
                spider.logger.warning(
                    f"Dropping item: missing required field '{field}'"
                )
                from scrapy.exceptions import DropItem
                raise DropItem(f"Missing required field: {field}")

        # Strip whitespace from text fields
        for field_name in adapter.field_names():
            value = adapter.get(field_name)
            if isinstance(value, str):
                adapter[field_name] = value.strip()

        # Ensure job_id exists (fallback for items that don't have it as property)
        if not adapter.get("job_id"):
            url = adapter.get("url", "")
            adapter["job_id"] = hashlib.sha256(url.encode()).hexdigest()

        return item


class NLPPipeline:
    """
    Pipeline step 2: Extract skills from description using spaCy.
    
    Lazy-loads the spaCy model on first spider open to avoid
    loading it when NLP is not needed (e.g., dry run spiders).
    """

    def __init__(self):
        self._nlp = None
        self._enabled = True

    def open_spider(self, spider):
        """Load spaCy model and EntityRuler patterns."""
        try:
            import spacy

            patterns_path = os.path.join(
                os.path.dirname(os.path.dirname(__file__)),
                "data", "skills_patterns.jsonl"
            )

            if not os.path.exists(patterns_path):
                spider.logger.warning(
                    f"Skills patterns file not found: {patterns_path}. "
                    f"NLP extraction disabled."
                )
                self._enabled = False
                return

            spider.logger.info("Loading spaCy pipeline for skill extraction...")
            try:
                self._nlp = spacy.load("fr_core_news_md", disable=["parser", "ner"])
                spider.logger.info("spaCy model loaded: fr_core_news_md")
            except OSError as e:
                # EntityRuler patterns only need tokenization.
                spider.logger.warning(
                    f"spaCy model fr_core_news_md not found ({e}). "
                    "Falling back to spacy.blank('fr') for pattern matching only."
                )
                self._nlp = spacy.blank("fr")

            ruler = self._nlp.add_pipe("entity_ruler")
            ruler.from_disk(patterns_path)
            spider.logger.info("EntityRuler patterns loaded successfully")

        except ImportError:
            spider.logger.warning("spaCy not installed — NLP extraction disabled")
            self._enabled = False
        except OSError as e:
            spider.logger.warning(f"spaCy pipeline init failed: {e} — NLP extraction disabled")
            self._enabled = False

    def process_item(self, item, spider):
        if not self._enabled or self._nlp is None:
            return item

        adapter = ItemAdapter(item)
        description = adapter.get("description", "")

        if description:
            doc = self._nlp(description[:5000])
            skills = sorted({ent.text.lower() for ent in doc.ents})
            
            # Merge with any skills already extracted by the spider
            existing_skills = adapter.get("skills_raw", []) or []
            all_skills = sorted(set(skills) | {s.lower() for s in existing_skills})
            adapter["skills_raw"] = all_skills

        return item


class PostgresPipeline:
    """
    Pipeline step 3: Persist each processed JobItem to PostgreSQL.
    
    Uses the Repository Pattern with atomic upsert (ON CONFLICT DO UPDATE)
    for cross-source deduplication via job_id.
    
    Falls back gracefully if DATABASE_URL is not configured (e.g., local dev).
    """

    def __init__(self):
        self._session = None
        self._job_repo = None
        self._company_repo = None
        self._enabled = True
        self._stats = {"inserted": 0, "updated": 0, "errors": 0}

    def open_spider(self, spider):
        """Initialize database connection and repositories."""
        try:
            database_url = os.environ.get("DATABASE_URL")
            if not database_url:
                spider.logger.info(
                    "DATABASE_URL not set — PostgresPipeline disabled. "
                    "Data will only be saved to JSON via FEEDS."
                )
                self._enabled = False
                return

            from database.connection import SessionFactory
            from database.repositories.job_repository import JobRepository
            from database.repositories.company_repository import CompanyRepository

            self._session = SessionFactory.get_session()
            self._job_repo = JobRepository(self._session)
            self._company_repo = CompanyRepository(self._session)
            spider.logger.info("PostgresPipeline connected to database")

        except Exception as e:
            spider.logger.error(f"PostgresPipeline failed to connect: {e}")
            self._enabled = False

    def process_item(self, item, spider):
        if not self._enabled:
            return item

        adapter = ItemAdapter(item)

        try:
            # Resolve company
            company_name = adapter.get("company", "Confidentiel")
            company = self._company_repo.get_or_create(company_name)

            # Build job data for upsert
            salary_text = adapter.get("salary")
            salary_min, salary_max = parse_salary_range(salary_text)

            job_data = {
                "job_id": adapter.get("job_id", ""),
                "title": adapter.get("title", ""),
                "company_id": company.id,
                "location": adapter.get("location"),
                "description": adapter.get("description"),
                "salary": salary_text,
                "salary_min": salary_min,
                "salary_max": salary_max,
                "contract_type": adapter.get("contract_type"),
                "posted_date": adapter.get("posted_date"),
                "source": adapter.get("source", "unknown"),
                "url": adapter.get("url"),
                "skills": adapter.get("skills_raw", []),
            }

            # Atomic upsert
            existing = self._job_repo.get_by_job_id(job_data["job_id"])
            self._job_repo.upsert(job_data)
            self._session.commit()

            if existing:
                self._stats["updated"] += 1
            else:
                self._stats["inserted"] += 1

        except Exception as e:
            self._session.rollback()
            self._stats["errors"] += 1
            spider.logger.error(f"PostgresPipeline error: {e}")

        return item

    def close_spider(self, spider):
        """Close database connection and log stats."""
        if self._enabled and self._session:
            self._session.close()
            spider.logger.info(
                f"PostgresPipeline stats: "
                f"{self._stats['inserted']} inserted, "
                f"{self._stats['updated']} updated, "
                f"{self._stats['errors']} errors"
            )


# Keep original pipeline for backward compatibility
class ScrapingPipeline:
    def process_item(self, item, spider):
        return item
