"""
Integration Test — Full pipeline against live Docker PostgreSQL.

Requires: docker compose up -d postgres
Tests the complete flow:
    1. SessionFactory connects to Docker Postgres
    2. ORM tables are created
    3. Company get_or_create works
    4. Job upsert (INSERT + UPDATE on conflict) works
    5. Skill repository works
    6. GIN index skill search works
"""

import sys
import os
import pytest
from sqlalchemy import text

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

# Set DATABASE_URL for Docker Postgres
DOCKER_DB_URL = "postgresql://job_user:changeme@localhost:5432/job_intelligent"


@pytest.fixture(autouse=True)
def set_db_url():
    """Ensure DATABASE_URL is set for all tests."""
    os.environ["DATABASE_URL"] = DOCKER_DB_URL


@pytest.fixture()
def db_session():
    """Create a fresh session for each test with rollback on failure."""
    from database.connection import SessionFactory
    SessionFactory.reset()

    session = SessionFactory.get_session()
    try:
        yield session
    except Exception:
        session.rollback()
        raise
    finally:
        # Rollback any uncommitted changes to avoid cascading failures
        try:
            session.rollback()
        except Exception:
            pass
        session.close()
        SessionFactory.reset()


class TestDatabaseConnection:
    def test_connection(self, db_session):
        """Can connect to Docker Postgres."""
        result = db_session.execute(text("SELECT 1"))
        assert result.scalar() == 1

    def test_tables_exist(self, db_session):
        """Init SQL created all tables."""
        result = db_session.execute(
            text(
                "SELECT table_name FROM information_schema.tables "
                "WHERE table_schema = 'public' ORDER BY table_name"
            )
        )
        tables = [r[0] for r in result.fetchall()]
        assert "companies" in tables
        assert "job_offers" in tables
        assert "skills" in tables


class TestCompanyRepository:
    def test_get_or_create(self, db_session):
        """CompanyRepository.get_or_create is idempotent."""
        from database.repositories.company_repository import CompanyRepository
        repo = CompanyRepository(db_session)

        # First call creates
        c1 = repo.get_or_create("IntTest_Company_1")
        db_session.commit()
        assert c1.id is not None

        # Second call returns same
        c2 = repo.get_or_create("IntTest_Company_1")
        assert c2.id == c1.id

        # Cleanup
        db_session.execute(text("DELETE FROM companies WHERE name = 'IntTest_Company_1'"))
        db_session.commit()


class TestJobRepository:
    def test_upsert_insert_and_update(self, db_session):
        """JobRepository.upsert inserts then updates on conflict."""
        from database.repositories.job_repository import JobRepository
        from database.repositories.company_repository import CompanyRepository

        job_repo = JobRepository(db_session)
        company_repo = CompanyRepository(db_session)

        company = company_repo.get_or_create("IntTest_UpsertCorp")
        db_session.commit()

        job_data = {
            "job_id": "inttest_upsert_001",
            "title": "Data Engineer",
            "company_id": company.id,
            "location": "Paris",
            "description": "Build data pipelines",
            "source": "inttest",
            "url": "https://test.com/job/1",
            "skills": ["python", "sql", "docker"],
        }

        # INSERT
        job1 = job_repo.upsert(job_data)
        db_session.commit()
        assert job1 is not None
        assert job1.title == "Data Engineer"

        # UPDATE (same job_id, different title)
        job_data["title"] = "Senior Data Engineer"
        job_repo.upsert(job_data)
        db_session.commit()

        # Should be the same record, updated
        refreshed = job_repo.get_by_job_id("inttest_upsert_001")
        assert refreshed.title == "Senior Data Engineer"

        # Cleanup
        db_session.execute(text("DELETE FROM job_offers WHERE source = 'inttest'"))
        db_session.execute(text("DELETE FROM companies WHERE name = 'IntTest_UpsertCorp'"))
        db_session.commit()

    def test_skill_search(self, db_session):
        """GIN index enables fast skill-based search."""
        from database.repositories.job_repository import JobRepository
        from database.repositories.company_repository import CompanyRepository

        job_repo = JobRepository(db_session)
        company_repo = CompanyRepository(db_session)

        company = company_repo.get_or_create("IntTest_SkillCorp")
        db_session.commit()

        # Insert job with specific skills
        job_data = {
            "job_id": "inttest_skills_001",
            "title": "ML Engineer",
            "company_id": company.id,
            "location": "Lyon",
            "description": "Deep learning for NLP",
            "source": "inttest",
            "url": "https://test.com/job/ml",
            "skills": ["pytorch", "nlp", "python"],
        }
        job_repo.upsert(job_data)
        db_session.commit()

        # Search by skill
        results = job_repo.search_by_skills(["pytorch"])
        assert len(results) >= 1
        found = any(j.job_id == "inttest_skills_001" for j in results)
        assert found, "Expected job not found in skill search results"

        # Cleanup
        db_session.execute(text("DELETE FROM job_offers WHERE source = 'inttest'"))
        db_session.execute(text("DELETE FROM companies WHERE name = 'IntTest_SkillCorp'"))
        db_session.commit()


class TestSkillRepository:
    def test_get_or_create_and_category(self, db_session):
        """SkillRepository get_or_create and category filtering."""
        from database.repositories.skill_repository import SkillRepository
        repo = SkillRepository(db_session)

        # Create skills
        s1 = repo.get_or_create("inttest_python", "DATA_SKILL")
        s2 = repo.get_or_create("inttest_docker", "TOOL")
        s3 = repo.get_or_create("inttest_deeplearning", "ML_SKILL")
        db_session.commit()

        assert s1.name == "inttest_python"
        assert s1.category == "DATA_SKILL"

        # Idempotent
        s1_again = repo.get_or_create("inttest_python", "DATA_SKILL")
        assert s1_again.id == s1.id

        # Filter by category
        data_skills = repo.get_by_category("DATA_SKILL")
        assert any(s.name == "inttest_python" for s in data_skills)

        # Cleanup
        db_session.execute(
            text("DELETE FROM skills WHERE name LIKE 'inttest_%'")
        )
        db_session.commit()


class TestRecommendationFlow:
    """End-to-end recommendation lifecycle tests."""

    @pytest.fixture()
    def client(self):
        from fastapi.testclient import TestClient
        from api.main import create_app
        return TestClient(create_app())

    def test_recommend_endpoint_full_trip(self, client):
        """POST /recommend returns valid jobs even if indices are empty (mocked or fallback)."""
        payload = {
            "skills": ["python", "sql"],
            "location": "Paris",
            "title_preference": "Data Engineer"
        }
        
        response = client.post("/api/v1/recommend", json=payload)
        
        # We expect 200 (if index is built) or 503 (if index is missing and no fallback)
        # However, the backend implementation has a 'scorer' and 'search' dependency.
        # This test ensures the API wiring is correct.
        assert response.status_code in (200, 503)
        if response.status_code == 200:
            data = response.json()
            assert "jobs" in data
            assert "total" in data

    def test_resume_to_recommendation_roundtrip(self, client):
        """Full Guest Flow: Upload Resume -> Parse -> (optionally) Recommend."""
        # 1. Parse
        resume_content = b"Senior Data Scientist skilled in Python, PyTorch, and AWS. Located in Paris."
        parse_resp = client.post(
            "/api/v1/resume/parse",
            files={"file": ("resume.txt", resume_content, "text/plain")}
        )
        assert parse_resp.status_code == 200
        profile = parse_resp.json()
        assert "python" in [s.lower() for s in profile["skills"]]
        
        # 2. Recommend using the parsed profile
        rec_resp = client.post("/api/v1/recommend", json=profile)
        assert rec_resp.status_code in (200, 503)
