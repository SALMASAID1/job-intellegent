"""
Pytest configuration and shared fixtures for all tests
"""
import os
import sys
import pytest
from pathlib import Path
from dotenv import load_dotenv

# Add project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# Load environment variables
env_file = project_root / '.env'
if env_file.exists():
    load_dotenv(dotenv_path=env_file)


# ============================================================
# ENVIRONMENT & CONFIG FIXTURES
# ============================================================

@pytest.fixture(scope="session")
def project_root_path():
    """Return the project root directory path"""
    return Path(__file__).parent.parent


@pytest.fixture(scope="session")
def serpapi_key():
    """Get SerpAPI key from environment"""
    api_key = os.getenv('SERPAPI_API_KEY')
    if not api_key or api_key == "YOUR_SERPAPI_API_KEY":
        pytest.skip("SERPAPI_API_KEY not set in environment")
    return api_key


@pytest.fixture(scope="session")
def test_output_dir(project_root_path):
    """Create and return test output directory"""
    output_dir = project_root_path / "tests" / "output"
    output_dir.mkdir(exist_ok=True, parents=True)
    return output_dir


# ============================================================
# GOOGLE JOBS SPIDER FIXTURES
# ============================================================

@pytest.fixture
def google_job_spider_params():
    """Default parameters for GoogleJobSpider tests"""
    return {
        "query": "Software Engineer",
        "location": "Paris, France",
        "language": "fr",
        "country": "fr"
    }


@pytest.fixture
def sample_google_job_data():
    """Sample job data from Google Jobs API response"""
    return {
        "title": "Senior Python Developer",
        "company_name": "Tech Corp",
        "location": "Paris, France",
        "via": "LinkedIn",
        "description": "We are looking for a Senior Python Developer...",
        "job_id": "test123",
        "thumbnail": "https://example.com/logo.png",
        "detected_extensions": {
            "posted_at": "il y a 2 jours",
            "schedule_type": "À plein temps",
            "work_from_home": False,
        },
        "apply_options": [
            {"link": "https://example.com/apply"}
        ],
        "share_link": "https://example.com/share",
        "related_links": []
    }


# ============================================================
# TEST MARKERS
# ============================================================

def pytest_configure(config):
    """Configure custom pytest markers"""
    config.addinivalue_line(
        "markers", "unit: Unit tests that don't require external services"
    )
    config.addinivalue_line(
        "markers", "integration: Integration tests that may call external APIs"
    )
    config.addinivalue_line(
        "markers", "slow: Tests that take a long time to run"
    )
    config.addinivalue_line(
        "markers", "spider: Tests for Scrapy spiders"
    )


# ============================================================
# MOCK RESPONSE FIXTURES
# ============================================================

@pytest.fixture
def mock_serpapi_response():
    """Mock SerpAPI response with job results"""
    return {
        "search_metadata": {
            "id": "test123",
            "status": "Success",
            "created_at": "2026-03-20 00:00:00 UTC",
        },
        "search_parameters": {
            "q": "Software Engineer",
            "location": "Paris, France"
        },
        "jobs_results": [
            {
                "title": "Senior Software Engineer",
                "company_name": "Example Corp",
                "location": "Paris, France",
                "via": "LinkedIn",
                "description": "Great job opportunity",
                "job_id": "job123",
                "detected_extensions": {
                    "posted_at": "il y a 1 jour",
                    "schedule_type": "À plein temps"
                },
                "apply_options": [{"link": "https://example.com/apply"}]
            }
        ]
    }


@pytest.fixture
def mock_empty_serpapi_response():
    """Mock SerpAPI response with no results"""
    return {
        "search_metadata": {
            "id": "test456",
            "status": "Success",
        },
        "search_parameters": {
            "q": "Nonexistent Job",
            "location": "Unknown"
        },
        "jobs_results": []
    }
