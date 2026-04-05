"""
Google Jobs Spider using SerpAPI
Scrapes job listings from Google Jobs and yields structured data
"""
import scrapy
import json
import os
from datetime import datetime
from typing import Dict, Any, Optional


class GoogleJobSpider(scrapy.Spider):
    """Spider to scrape job listings from Google Jobs via SerpAPI"""

    name = "google_jobs"
    allowed_domains = []  # SerpAPI doesn't require domain restrictions

    custom_settings = {
        'CONCURRENT_REQUESTS': 1,  # SerpAPI rate limiting
        'DOWNLOAD_DELAY': 2,  # Be respectful to the API
        'ROBOTSTXT_OBEY': False,  # API doesn't have robots.txt
    }

    def __init__(self, query: str = "Data Engineer", location: str = "France",
                 language: str = "fr", country: str = "fr", *args, **kwargs):
        super(GoogleJobSpider, self).__init__(*args, **kwargs)
        self.query = query
        self.location = location
        self.language = language
        self.country = country
        self.api_key = self.get_api_key()

    def get_api_key(self) -> str:
        """Get SerpAPI key from environment variable"""
        api_key = os.getenv('SERPAPI_API_KEY')
        if not api_key:
            self.logger.warning("SERPAPI_API_KEY not found in environment variables")
            api_key = "YOUR_SERPAPI_API_KEY"
        return api_key

    def start_requests(self):
        """Generate initial API request to SerpAPI"""
        base_url = "https://serpapi.com/search.json"

        params = {
            "engine": "google_jobs",
            "q": self.query,
            "location": self.location,
            "hl": self.language,
            "gl": self.country,
            "api_key": self.api_key
        }

        # Build URL with parameters
        url = f"{base_url}?{'&'.join([f'{k}={v}' for k, v in params.items()])}"

        self.logger.info(f"Starting Google Jobs scrape for query: {self.query} in {self.location}")

        yield scrapy.Request(
            url=url,
            callback=self.parse,
            dont_filter=True,
            meta={'query': self.query, 'location': self.location}
        )

    def parse(self, response):
        """Parse the API response and extract job listings"""
        try:
            data = json.loads(response.text)
            jobs = data.get("jobs_results", [])

            self.logger.info(f"Found {len(jobs)} jobs for query: {response.meta['query']}")

            for job in jobs:
                yield self.parse_job(job, response.meta)

            # Handle pagination if available
            next_page = data.get("serpapi_pagination", {}).get("next")
            if next_page:
                yield scrapy.Request(
                    url=next_page,
                    callback=self.parse,
                    dont_filter=True,
                    meta=response.meta
                )

        except json.JSONDecodeError as e:
            self.logger.error(f"JSON decode error: {e}")
        except Exception as e:
            self.logger.error(f"Error parsing response: {e}")

    def parse_job(self, job: Dict[str, Any], meta: Dict[str, Any]) -> Dict[str, Any]:
        """Parse individual job listing into structured format"""

        # Extract salary information
        salary_info = self.extract_salary(job)

        # Extract skills/requirements from description
        description = job.get("description", "")

        # Build structured job item
        job_item = {
            # Basic Information
            "title": job.get("title"),
            "company_name": job.get("company_name"),
            "location": job.get("location"),
            "via": job.get("via"),  # Source platform (LinkedIn, Indeed, etc.)

            # Job Details
            "description": description,
            "job_id": job.get("job_id"),
            "thumbnail": job.get("thumbnail"),

            # Employment Details
            "detected_extensions": {
                "posted_at": self.extract_extension(job, "posted_at"),
                "schedule_type": self.extract_extension(job, "schedule_type"),
                "work_from_home": self.extract_extension(job, "work_from_home", False),
            },

            # Salary Information
            "salary": salary_info,

            # Links
            "apply_link": self.get_apply_link(job),
            "share_link": job.get("share_link"),

            # Related Jobs
            "related_links": job.get("related_links", []),

            # Metadata
            "scraped_at": datetime.utcnow().isoformat(),
            "search_query": meta.get('query'),
            "search_location": meta.get('location'),
            "source": "google_jobs",

            # Raw data for debugging
            "raw_data": job
        }

        return job_item

    def extract_salary(self, job: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Extract and normalize salary information"""
        detected_extensions = job.get("detected_extensions", {})

        salary_info = None

        # Try to get salary from various fields
        if "salary" in detected_extensions:
            salary_info = {
                "raw": detected_extensions.get("salary"),
                "currency": self.detect_currency(detected_extensions.get("salary", "")),
                "period": self.detect_period(detected_extensions.get("salary", ""))
            }

        return salary_info

    def extract_extension(self, job: Dict[str, Any], key: str, default: Any = None) -> Any:
        """Safely extract value from detected_extensions"""
        return job.get("detected_extensions", {}).get(key, default)

    def get_apply_link(self, job: Dict[str, Any]) -> Optional[str]:
        """Get the application link"""
        apply_options = job.get("apply_options", [])
        if apply_options and len(apply_options) > 0:
            return apply_options[0].get("link")
        return None

    def detect_currency(self, salary_text: str) -> str:
        """Detect currency from salary text"""
        if "€" in salary_text or "EUR" in salary_text.upper():
            return "EUR"
        elif "$" in salary_text or "USD" in salary_text.upper():
            return "USD"
        elif "£" in salary_text or "GBP" in salary_text.upper():
            return "GBP"
        return "UNKNOWN"

    def detect_period(self, salary_text: str) -> str:
        """Detect salary period from text"""
        text_lower = salary_text.lower()
        if "an" in text_lower or "year" in text_lower or "annual" in text_lower:
            return "yearly"
        elif "mois" in text_lower or "month" in text_lower:
            return "monthly"
        elif "heure" in text_lower or "hour" in text_lower:
            return "hourly"
        elif "jour" in text_lower or "day" in text_lower:
            return "daily"
        return "unknown"


# Standalone function for testing/CLI usage
def scrape_google_jobs_to_json(query: str = "Data Scientist",
                               location: str = "France",
                               output_file: str = "google_jobs.json") -> None:
    """
    Scrape Google Jobs and save to JSON file

    Args:
        query: Job search query
        location: Search location
        output_file: Output JSON file path
    """
    try:
        from serpapi import GoogleSearch

        api_key = os.getenv('SERPAPI_API_KEY', 'YOUR_SERPAPI_API_KEY')

        params = {
            "engine": "google_jobs",
            "q": query,
            "location": location,
            "hl": "fr",
            "gl": "fr",
            "api_key": api_key
        }

        print(f"Fetching jobs for '{query}' in {location}...")
        search = GoogleSearch(params)
        results = search.get_dict()
        jobs = results.get("jobs_results", [])

        # Structure the data
        structured_jobs = []
        for job in jobs:
            structured_job = {
                "title": job.get("title"),
                "company": job.get("company_name"),
                "location": job.get("location"),
                "description": job.get("description"),
                "via": job.get("via"),
                "posted_at": job.get("detected_extensions", {}).get("posted_at"),
                "salary": job.get("detected_extensions", {}).get("salary"),
                "schedule_type": job.get("detected_extensions", {}).get("schedule_type"),
                "apply_link": job.get("apply_options", [{}])[0].get("link") if job.get("apply_options") else None,
                "job_id": job.get("job_id"),
                "scraped_at": datetime.utcnow().isoformat()
            }
            structured_jobs.append(structured_job)

        # Save to JSON
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(structured_jobs, f, ensure_ascii=False, indent=2)

        print(f"✓ Successfully saved {len(structured_jobs)} jobs to {output_file}")

        # Print preview
        if structured_jobs:
            print(f"\n--- First Job Preview ---")
            first = structured_jobs[0]
            print(f"Title: {first['title']}")
            print(f"Company: {first['company']}")
            print(f"Location: {first['location']}")
            print(f"Via: {first['via']}")

        return structured_jobs

    except Exception as e:
        print(f"Error: {e}")
        return None


if __name__ == "__main__":
    # Test the standalone function
    scrape_google_jobs_to_json(
        query="Data Engineer",
        location="France",
        output_file="google_jobs_output.json"
    )
