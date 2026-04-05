"""
Pytest tests for GoogleJobSpider class
Tests the spider using Scrapy framework with proper pytest structure
"""
import pytest
import json
import os
from pathlib import Path
from scrapy.crawler import CrawlerProcess
from unittest.mock import Mock, patch

from scraping.spiders.google_job_spider import GoogleJobSpider


@pytest.mark.spider
@pytest.mark.unit
class TestGoogleJobSpider:
    """Unit tests for GoogleJobSpider class"""

    def test_spider_name(self):
        """Test spider has correct name"""
        assert GoogleJobSpider.name == "google_jobs"

    def test_spider_initialization_defaults(self):
        """Test spider initializes with default parameters"""
        spider = GoogleJobSpider()

        assert spider.query == "Data Engineer"
        assert spider.location == "France"
        assert spider.language == "fr"
        assert spider.country == "fr"

    def test_spider_initialization_custom_params(self):
        """Test spider initializes with custom parameters"""
        spider = GoogleJobSpider(
            query="Python Developer",
            location="Paris, France",
            language="en",
            country="us"
        )

        assert spider.query == "Python Developer"
        assert spider.location == "Paris, France"
        assert spider.language == "en"
        assert spider.country == "us"

    def test_get_api_key_from_env(self, monkeypatch):
        """Test API key retrieval from environment"""
        monkeypatch.setenv("SERPAPI_API_KEY", "test_key_123")
        spider = GoogleJobSpider()

        assert spider.api_key == "test_key_123"

    def test_get_api_key_missing(self, monkeypatch, caplog):
        """Test behavior when API key is missing"""
        monkeypatch.delenv("SERPAPI_API_KEY", raising=False)
        spider = GoogleJobSpider()

        assert spider.api_key == "YOUR_SERPAPI_API_KEY"

    def test_detect_currency(self):
        """Test currency detection from salary text"""
        spider = GoogleJobSpider()

        assert spider.detect_currency("50000€ par an") == "EUR"
        assert spider.detect_currency("$80,000 per year") == "USD"
        assert spider.detect_currency("£60,000 annually") == "GBP"
        assert spider.detect_currency("50000 par an") == "UNKNOWN"

    def test_detect_period(self):
        """Test salary period detection"""
        spider = GoogleJobSpider()

        assert spider.detect_period("50000€ par an") == "yearly"
        assert spider.detect_period("4000€ par mois") == "monthly"
        assert spider.detect_period("25€ par heure") == "hourly"
        assert spider.detect_period("200€ par jour") == "daily"
        assert spider.detect_period("negotiable") == "unknown"

    def test_extract_salary(self, sample_google_job_data):
        """Test salary extraction and normalization"""
        spider = GoogleJobSpider()

        # Job with salary
        job_with_salary = sample_google_job_data.copy()
        job_with_salary["detected_extensions"]["salary"] = "50000€ par an"

        salary_info = spider.extract_salary(job_with_salary)

        assert salary_info is not None
        assert salary_info["raw"] == "50000€ par an"
        assert salary_info["currency"] == "EUR"
        assert salary_info["period"] == "yearly"

    def test_extract_salary_missing(self):
        """Test salary extraction when no salary present"""
        spider = GoogleJobSpider()
        job_no_salary = {"detected_extensions": {}}

        salary_info = spider.extract_salary(job_no_salary)

        assert salary_info is None

    def test_get_apply_link(self, sample_google_job_data):
        """Test extraction of apply link"""
        spider = GoogleJobSpider()

        apply_link = spider.get_apply_link(sample_google_job_data)

        assert apply_link == "https://example.com/apply"

    def test_get_apply_link_missing(self):
        """Test apply link when not present"""
        spider = GoogleJobSpider()
        job_no_link = {"apply_options": []}

        apply_link = spider.get_apply_link(job_no_link)

        assert apply_link is None

    def test_parse_job(self, sample_google_job_data):
        """Test parsing individual job listing"""
        spider = GoogleJobSpider()
        meta = {"query": "Software Engineer", "location": "Paris, France"}

        job_item = spider.parse_job(sample_google_job_data, meta)

        assert job_item["title"] == "Senior Python Developer"
        assert job_item["company_name"] == "Tech Corp"
        assert job_item["location"] == "Paris, France"
        assert job_item["via"] == "LinkedIn"
        assert job_item["search_query"] == "Software Engineer"
        assert job_item["search_location"] == "Paris, France"
        assert job_item["source"] == "google_jobs"
        assert "scraped_at" in job_item
        assert "raw_data" in job_item

    def test_extract_extension(self, sample_google_job_data):
        """Test safe extraction from detected_extensions"""
        spider = GoogleJobSpider()

        posted_at = spider.extract_extension(sample_google_job_data, "posted_at")
        schedule = spider.extract_extension(sample_google_job_data, "schedule_type")
        missing = spider.extract_extension(sample_google_job_data, "nonexistent", "default")

        assert posted_at == "il y a 2 jours"
        assert schedule == "À plein temps"
        assert missing == "default"


@pytest.mark.spider
@pytest.mark.integration
@pytest.mark.slow
class TestGoogleJobSpiderIntegration:
    """Integration tests for GoogleJobSpider - requires API key"""

    @pytest.mark.forked
    def test_spider_run_with_crawlerprocess(self, serpapi_key, test_output_dir, google_job_spider_params):
        """Test running spider with CrawlerProcess"""
        output_file = test_output_dir / "test_spider_output.json"

        process = CrawlerProcess(settings={
            'FEEDS': {
                str(output_file): {
                    'format': 'json',
                    'overwrite': True,
                },
            },
            'LOG_LEVEL': 'ERROR',  # Suppress logs during test
            'CONCURRENT_REQUESTS': 1,
            'DOWNLOAD_DELAY': 2,
        })

        process.crawl(GoogleJobSpider, **google_job_spider_params)
        process.start()

        # Verify output file was created
        assert output_file.exists()

        # Verify it contains valid JSON
        with open(output_file, 'r', encoding='utf-8') as f:
            data = json.load(f)

        assert isinstance(data, list)

    @pytest.mark.forked
    @pytest.mark.parametrize("query,location,expected_min_jobs", [
        ("Software Engineer", "Paris, France", 1),
        ("Python Developer", "Paris, France", 0),  # May or may not find jobs
    ])
    def test_spider_different_queries(self, serpapi_key, test_output_dir, query, location, expected_min_jobs):
        """Test spider with different query parameters"""
        output_file = test_output_dir / f"test_{query.replace(' ', '_').lower()}.json"

        process = CrawlerProcess(settings={
            'FEEDS': {
                str(output_file): {'format': 'json', 'overwrite': True},
            },
            'LOG_LEVEL': 'ERROR',
        })

        process.crawl(GoogleJobSpider, query=query, location=location)
        process.start()

        assert output_file.exists()

        with open(output_file, 'r') as f:
            jobs = json.load(f)

        assert len(jobs) >= expected_min_jobs


@pytest.mark.spider
@pytest.mark.unit
class TestGoogleJobSpiderMocked:
    """Unit tests with mocked responses"""

    def test_parse_with_jobs(self, mock_serpapi_response):
        """Test parse method with job results"""
        spider = GoogleJobSpider()

        # Create mock response
        response = Mock()
        response.text = json.dumps(mock_serpapi_response)
        response.meta = {"query": "Software Engineer", "location": "Paris, France"}

        # Parse the response
        results = list(spider.parse(response))

        assert len(results) == 1
        assert results[0]["title"] == "Senior Software Engineer"
        assert results[0]["company_name"] == "Example Corp"

    def test_parse_empty_results(self, mock_empty_serpapi_response):
        """Test parse method with no results"""
        spider = GoogleJobSpider()

        response = Mock()
        response.text = json.dumps(mock_empty_serpapi_response)
        response.meta = {"query": "Nonexistent Job", "location": "Unknown"}

        results = list(spider.parse(response))

        assert len(results) == 0
