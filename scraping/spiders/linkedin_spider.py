import scrapy
from urllib.parse import urlencode
from scraping.base_spider import BaseJobSpider
from scraping.items import JobItem

class LinkedInSpider(BaseJobSpider):
    name = "linkedin"
    
    # Use the guest API endpoint for stability
    api_url = "https://www.linkedin.com/jobs-guest/jobs/api/seeMoreJobPostings/search"

    custom_settings = {
        # LinkedIn is extremely sensitive to concurrency
        'CONCURRENT_REQUESTS': 1,
        'DOWNLOAD_DELAY': 3, # Higher delay for safety
        'DEFAULT_REQUEST_HEADERS': {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36',
            'Accept-Language': 'en-US,en;q=0.9',
            'Referer': 'https://www.linkedin.com/jobs/search'
        }
    }

    async def start(self):
        for keyword in self.config.keywords:
            # LinkedIn uses 'start' for pagination (0, 25, 50...)
            params = {
                "keywords": keyword,
                "location": self.config.location,
                "start": 0
            }
            url = f"{self.api_url}?{urlencode(params)}"
            
            yield scrapy.Request(
                url=url,
                callback=self.parse,
                meta={'keyword': keyword, 'start': 0},
                dont_filter=True
            )

    def parse(self, response):
        # The Guest API returns <li> cards directly
        job_cards = response.css("li")
        
        if not job_cards:
            self.logger.warning(f" No jobs found or blocked on {response.meta['keyword']}")
            return

        for card in job_cards:
            # Logic: We extract data using the guest-view CSS classes (Updated 2026)
            yield JobItem(
                title=card.css(".base-search-card__title::text").get(default="").strip(),
                company=card.css(".base-search-card__subtitle a::text").get(default="").strip(),
                location=card.css(".job-search-card__location::text").get(default="").strip(),
                description="Click URL for full description", # Guest view hides full text
                url=card.css(".base-card__full-link::attr(href)").get(default="").split('?')[0],
                source="linkedin",
                posted_date=card.css("time::attr(datetime)").get(),
                contract_type=None, # LinkedIn guest view is limited
                salary=None,
                skills_raw=[]
            )

        # Senior Pagination: Check if we should fetch the next batch
        current_start = response.meta['start']
        next_start = current_start + 25
        
        # Respect the 'max_pages' from our config (assuming 25 jobs per page)
        if (next_start / 25) < self.config.max_pages:
            next_params = {
                "keywords": response.meta['keyword'],
                "location": self.config.location,
                "start": next_start
            }
            next_url = f"{self.api_url}?{urlencode(next_params)}"
            yield scrapy.Request(
                url=next_url,
                callback=self.parse,
                meta={'keyword': response.meta['keyword'], 'start': next_start}
            )