"""
Test script for Google Jobs scraping
This script tests the standalone function without requiring Scrapy
"""
import json
import os
from datetime import datetime
from pathlib import Path

# Load environment variables from .env file
try:
    from dotenv import load_dotenv
    # Load from project root .env file
    env_path = Path(__file__).parent.parent / '.env'
    load_dotenv(dotenv_path=env_path)
except ImportError:
    print("Warning: python-dotenv not installed. Set SERPAPI_API_KEY manually.")


def scrape_google_jobs_to_json(query: str = "Data Scientist",
                               location: str = "France",
                               output_file: str = "google_jobs.json"):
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
            # Extract salary info
            salary_raw = job.get("detected_extensions", {}).get("salary")
            salary_info = None
            if salary_raw:
                salary_info = {
                    "raw": salary_raw,
                    "currency": detect_currency(salary_raw),
                    "period": detect_period(salary_raw)
                }

            structured_job = {
                "title": job.get("title"),
                "company": job.get("company_name"),
                "location": job.get("location"),
                "description": job.get("description"),
                "via": job.get("via"),
                "posted_at": job.get("detected_extensions", {}).get("posted_at"),
                "salary": salary_info,
                "schedule_type": job.get("detected_extensions", {}).get("schedule_type"),
                "work_from_home": job.get("detected_extensions", {}).get("work_from_home", False),
                "apply_link": job.get("apply_options", [{}])[0].get("link") if job.get("apply_options") else None,
                "job_id": job.get("job_id"),
                "thumbnail": job.get("thumbnail"),
                "share_link": job.get("share_link"),
                "related_links": job.get("related_links", []),
                "scraped_at": datetime.utcnow().isoformat(),
                "source": "google_jobs"
            }
            structured_jobs.append(structured_job)

        # Save to JSON
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(structured_jobs, f, ensure_ascii=False, indent=2)

        print(f"✓ Successfully saved {len(structured_jobs)} jobs to {output_file}")

        # Print preview
        if structured_jobs:
            print(f"\n{'='*60}")
            print(f"FIRST JOB PREVIEW")
            print(f"{'='*60}")
            first = structured_jobs[0]
            print(f"Title:        {first['title']}")
            print(f"Company:      {first['company']}")
            print(f"Location:     {first['location']}")
            print(f"Via:          {first['via']}")
            print(f"Posted:       {first.get('posted_at', 'N/A')}")
            print(f"Salary:       {first.get('salary', {}).get('raw', 'N/A') if first.get('salary') else 'N/A'}")
            print(f"Schedule:     {first.get('schedule_type', 'N/A')}")
            print(f"Apply Link:   {first.get('apply_link', 'N/A')[:80]}...")
            print(f"{'='*60}")
            print(f"\nTotal jobs scraped: {len(structured_jobs)}")

        return structured_jobs

    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return None


def detect_currency(salary_text: str) -> str:
    """Detect currency from salary text"""
    if "€" in salary_text or "EUR" in salary_text.upper():
        return "EUR"
    elif "$" in salary_text or "USD" in salary_text.upper():
        return "USD"
    elif "£" in salary_text or "GBP" in salary_text.upper():
        return "GBP"
    return "UNKNOWN"


def detect_period(salary_text: str) -> str:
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


if __name__ == "__main__":
    # Test with different queries
    print("🚀 Testing Google Jobs Scraper\n")

    # Test 1: Software Engineer (broader query that returns results)
    print("\n[TEST 1] Searching for Software Engineer jobs in France...")
    jobs = scrape_google_jobs_to_json(
        location="France",
        output_file="google_jobs_software_engineer.json"
    )

    if jobs and len(jobs) > 0:
        print(f"\n✅ SUCCESS! Scraped {len(jobs)} jobs")
        print("\nTop 3 jobs:")
        for i, job in enumerate(jobs[:3], 1):
            print(f"  {i}. {job['title']}")
            print(f"     📍 {job['location']}")
            print(f"     🏢 {job['company']}")
    else:
        print("\n⚠️  No jobs found.")

    print("\n" + "="*60)
    print("Test completed! Check the generated JSON file.")
