# Tests Directory

Comprehensive test suite for the Job Intelligence project using pytest.

## Structure

```
tests/
├── conftest.py                      # Pytest fixtures and configuration
├── test_google_jobs_spider.py       # GoogleJobSpider tests
├── test_france_travail_api.py       # France Travail API tests
├── test_integration.py              # Integration tests
├── test_recommendation.py           # Recommendation system tests
└── output/                          # Test output files (auto-created)
```

## Running Tests

### Run All Tests

```bash
# Activate virtual environment
source .venv/bin/activate

# Load environment variables
export $(cat .env | grep SERPAPI_API_KEY | xargs)

# Run all tests
pytest

# Run with verbose output
pytest -v

# Run with coverage report
pytest --cov=scraping --cov-report=html
```

### Run Specific Test Categories

```bash
# Unit tests only (no external API calls)
pytest -m unit

# Integration tests (requires API keys)
pytest -m integration

# Spider tests
pytest -m spider

# Skip slow tests
pytest -m "not slow"
```

### Run Specific Test Files

```bash
# Test Google Jobs spider
pytest tests/test_google_jobs_spider.py

# Test France Travail API
pytest tests/test_france_travail_api.py

# Test specific class
pytest tests/test_google_jobs_spider.py::TestGoogleJobSpider

# Test specific method
pytest tests/test_google_jobs_spider.py::TestGoogleJobSpider::test_spider_name
```

## Test Markers

- **@pytest.mark.unit** - Fast unit tests, no external dependencies
- **@pytest.mark.integration** - Tests requiring external APIs
- **@pytest.mark.slow** - Long-running tests
- **@pytest.mark.spider** - Scrapy spider-specific tests

## Fixtures Available

From `conftest.py`:

- **serpapi_key** - SerpAPI key from environment (skips if not set)
- **test_output_dir** - Directory for test output files
- **google_job_spider_params** - Default spider parameters
- **sample_google_job_data** - Sample job data for testing
- **mock_serpapi_response** - Mocked API response with jobs
- **mock_empty_serpapi_response** - Mocked empty API response

## Environment Requirements

Ensure `.env` file contains:
```bash
SERPAPI_API_KEY=your_key_here
```

## Writing New Tests

Example test structure:

```python
import pytest

@pytest.mark.unit
def test_something(sample_google_job_data):
    """Test description"""
    # Arrange
    spider = GoogleJobSpider()

    # Act
    result = spider.some_method(sample_google_job_data)

    # Assert
    assert result == expected_value

@pytest.mark.integration
@pytest.mark.slow
def test_live_api(serpapi_key):
    """Test with real API call"""
    # This will be skipped if API key not set
    pass
```

## Debug Scripts

For manual testing and debugging, see: `utils/debug_scripts/`
