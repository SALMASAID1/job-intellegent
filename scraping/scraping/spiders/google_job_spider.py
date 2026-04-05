import json
import scrapy
from urllib.parse import urlencode
from typing import Iterable, Dict

from scraping.base_spider import BaseJobSpider
from scraping.items import JobItem

class GoogleJobSpider(BaseJobSpider):
    name = "google_jobs"
    base_url = "https://serpapi.com/search.json"

    def start_requests(self) -> Iterable[scrapy.Request]:
        # Fetch API Key from settings (populated by .env)
        api_key = self.settings.get("SERPAPI_API_KEY") or self.config.serp_api
        
        if not api_key:
            self.logger.error("SERPAPI_API_KEY is missing. Check your .env!" )
            return
        
        # self.logger.info(f"SERPAPI_API_KEY is {api_key} " )

        for keyword in self.config.keywords:
            params = {
                "engine": "google_jobs",
                "q": keyword,
                "location": self.config.location,
                "hl": "fr",
                "gl": "fr",
                "api_key": api_key
            }
            
            # Senior Move: Use urlencode for safety with special characters (e.g. C++, R&D)
            query_string = urlencode(params)
            url = f"{self.base_url}?{query_string}"
            
            yield scrapy.Request(
                url=url,
                callback=self.parse,
                meta={'keyword': keyword, 'page': 1, 'params': params},
                dont_filter=True 
            )

    def parse(self, response):
        try:
            data = json.loads(response.text)
            jobs = data.get("jobs_results", [])
            
            self.logger.info(f"Found {len(jobs)} jobs for '{response.meta['keyword']}'")

            for job in jobs:
                yield JobItem(
                    title=job.get("title", "Unknown"),
                    company=job.get("company_name", "Unknown"),
                    location=job.get("location", self.config.location),
                    description=job.get("description", ""),
                    url=self._extract_apply_link(job),
                    source="google_jobs",
                    salary=self._extract_salary(job),
                    contract_type=self._extract_extension(job, "schedule_type"),
                    posted_date=self._extract_extension(job, "posted_at"),
                    skills_raw=[] 
                )

            # --- Verified Pagination Logic ---
            current_page = response.meta['page']
            next_token = data.get("serpapi_pagination", {}).get("next_page_token")
            
            if next_token and current_page < self.config.max_pages:
                # Senior Move: Rebuild params to avoid URL bloat
                new_params = response.meta['params'].copy()
                new_params['next_page_token'] = next_token
                
                next_url = f"{self.base_url}?{urlencode(new_params)}"
                
                yield scrapy.Request(
                    url=next_url,
                    callback=self.parse,
                    meta={
                        'keyword': response.meta['keyword'], 
                        'page': current_page + 1,
                        'params': new_params # Pass updated params to the next page
                    }
                )

        except Exception as e:
            self.logger.error(f"⚠️ Critical Parsing Error: {str(e)}")

    def _extract_apply_link(self, job: Dict) -> str:
        options = job.get("apply_options", [])
        return options[0].get("link") if options else "N/A"

    def _extract_salary(self, job: Dict) -> str:
        return job.get("detected_extensions", {}).get("salary")

    def _extract_extension(self, job: Dict, key: str) -> str:
        return job.get("detected_extensions", {}).get(key)