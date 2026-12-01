"""
Unit Tests — Database Models & Repositories (Phase 3)
Tests run WITHOUT a database — they verify ORM model structure and logic.
"""

import sys
import os
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from database.models.base import Base, TimestampMixin
from database.models.job_offer import JobOffer
from database.models.company import Company
from database.models.skill import Skill


# ─────────────────────────────────────────────
# ORM Model Structure Tests
# ─────────────────────────────────────────────
class TestModels:
    def test_base_is_declarative(self):
        """Base is a proper SQLAlchemy DeclarativeBase."""
        assert hasattr(Base, 'metadata')
        assert hasattr(Base, 'registry')

    def test_job_offer_table_name(self):
        """JobOffer maps to 'job_offers' table."""
        assert JobOffer.__tablename__ == "job_offers"

    def test_job_offer_has_required_columns(self):
        """JobOffer has all required columns."""
        col_names = [c.name for c in JobOffer.__table__.columns]
        required = ["id", "job_id", "title", "company_id", "location",
                     "description", "source", "url", "skills",
                     "created_at", "updated_at"]
        for col in required:
            assert col in col_names, f"Missing column: {col}"

    def test_job_offer_job_id_is_unique(self):
        """job_id column has unique constraint."""
        col = JobOffer.__table__.c.job_id
        assert col.unique is True

    def test_job_offer_skills_is_array(self):
        """skills column is PostgreSQL ARRAY type."""
        from sqlalchemy import ARRAY
        col = JobOffer.__table__.c.skills
        assert isinstance(col.type, ARRAY)

    def test_company_table_name(self):
        """Company maps to 'companies' table."""
        assert Company.__tablename__ == "companies"

    def test_company_name_unique(self):
        """Company name has unique constraint."""
        col = Company.__table__.c.name
        assert col.unique is True

    def test_skill_table_name(self):
        """Skill maps to 'skills' table."""
        assert Skill.__tablename__ == "skills"

    def test_skill_has_category(self):
        """Skill has category column for NER labels."""
        col_names = [c.name for c in Skill.__table__.columns]
        assert "category" in col_names

    def test_timestamp_mixin_fields(self):
        """TimestampMixin adds created_at and updated_at."""
        # JobOffer uses TimestampMixin
        col_names = [c.name for c in JobOffer.__table__.columns]
        assert "created_at" in col_names
        assert "updated_at" in col_names


class TestJobOfferIndexes:
    def test_gin_index_on_skills(self):
        """GIN index exists on skills column."""
        indexes = {idx.name: idx for idx in JobOffer.__table__.indexes}
        assert "idx_jobs_skills" in indexes

    def test_btree_indexes_exist(self):
        """B-TREE indexes exist on key columns."""
        index_names = {idx.name for idx in JobOffer.__table__.indexes}
        expected = {"idx_jobs_title", "idx_jobs_location", "idx_jobs_source", "idx_jobs_created"}
        for name in expected:
            assert name in index_names, f"Missing index: {name}"


class TestConnectionFactory:
    def test_session_factory_requires_database_url(self):
        """SessionFactory raises ValueError if DATABASE_URL not set."""
        from database.connection import SessionFactory
        # Reset singleton to force re-initialization
        SessionFactory.reset()
        # Remove DATABASE_URL if set
        original = os.environ.pop("DATABASE_URL", None)
        try:
            with pytest.raises(ValueError, match="DATABASE_URL"):
                SessionFactory.get_engine()
        finally:
            if original:
                os.environ["DATABASE_URL"] = original
            SessionFactory.reset()


# ─────────────────────────────────────────────
# Items / Contract Tests
# ─────────────────────────────────────────────
class TestJobItem:
    def test_job_id_deterministic(self):
        """job_id is SHA256 of URL — always the same for same URL."""
        from scraping.items import JobItem
        item = JobItem(
            title="Data Engineer",
            company="ACME",
            location="Paris",
            description="Build pipelines",
            url="https://example.com/job/123",
            source="indeed",
        )
        id1 = item.job_id
        id2 = item.job_id
        assert id1 == id2
        assert len(id1) == 64  # SHA256 hex digest

    def test_different_urls_different_ids(self):
        """Different URLs produce different job_ids."""
        from scraping.items import JobItem
        item1 = JobItem(
            title="DE", company="A", location="P",
            description="D", url="https://a.com/1", source="s"
        )
        item2 = JobItem(
            title="DE", company="A", location="P",
            description="D", url="https://a.com/2", source="s"
        )
        assert item1.job_id != item2.job_id

    def test_to_dict_includes_job_id(self):
        """to_dict() includes the computed job_id."""
        from scraping.items import JobItem
        item = JobItem(
            title="DE", company="A", location="P",
            description="D", url="https://a.com/1", source="s"
        )
        d = item.to_dict()
        assert "job_id" in d
        assert d["job_id"] == item.job_id


class TestSourceSpiderParsing:
    def test_indeed_uses_current_job_card_link_selector(self):
        from scrapy.http import HtmlResponse
        from scraping.spiders.indeed_spider import IndeedSpider

        response = HtmlResponse(
            url="https://fr.indeed.com/jobs?q=data+engineer",
            body=b'''<div class="job_seen_beacon">
                <a class="jcs-JobTitle" href="/rc/clk?jk=abc123">Data Engineer</a>
                <div data-testid="company-name">ACME</div>
                <div data-testid="text-location">Paris</div>
            </div>''',
            encoding="utf-8",
        )

        request = next(IndeedSpider().parse(response))

        assert request.url == "https://fr.indeed.com/rc/clk?jk=abc123"
        assert request.meta["item_data"] == {
            "title": "Data Engineer",
            "company": "ACME",
            "location": "Paris",
            "url": "https://fr.indeed.com/viewjob?jk=abc123",
            "source": "indeed",
        }

    def test_france_travail_uses_offer_id_when_origin_url_is_missing(self):
        import json
        import scrapy
        from scrapy.http import JsonResponse
        from scraping.spiders.francetravail_spider import FranceTravailSpider

        request = scrapy.Request(
            "https://api.francetravail.io/partenaire/offresdemploi/v2/offres/search",
            meta={"keyword": "data engineer", "page": 0},
        )
        response = JsonResponse(
            url=request.url,
            body=json.dumps({
                "resultats": [{
                    "id": "123ABC",
                    "intitule": "Data Engineer",
                    "entreprise": {"nom": "ACME"},
                    "lieuTravail": {"libelle": "Paris"},
                }],
            }).encode(),
            request=request,
        )

        item = next(FranceTravailSpider().parse(response))

        assert item.url == "https://candidat.francetravail.fr/offres/recherche/detail/123ABC"
        assert item.job_id
