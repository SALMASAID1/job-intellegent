
import scrapy
from urllib.parse import urlencode
from scraping.base_spider import BaseJobSpider
from scraping.items import JobItem

class LinkedInSpider(BaseJobSpider):
    name = "linkedin"
    
    # Use the guest API endpoint for discovery
    api_url = "https://www.linkedin.com/jobs-guest/jobs/api/seeMoreJobPostings/search"

    custom_settings = {
        'CONCURRENT_REQUESTS': 1,
        'DOWNLOAD_DELAY': 4, # Senior Note: Increase delay when visiting individual job pages
        'DEFAULT_REQUEST_HEADERS': {
            'Accept-Language': 'en-US,en;q=0.9',
            'Referer': 'https://www.linkedin.com/jobs/search'
        }
    }

    async def start(self):
        """Standard pagination start logic"""
        for keyword in self.config.keywords:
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
        """Discovery Phase: Extract URLs and follow them."""
        job_cards = response.css("li")
        
        if not job_cards:
            self.logger.warning(f"⚠️ No jobs found or blocked on {response.meta['keyword']}")
            return

        for card in job_cards:
            # Clean URL to remove tracking parameters
            raw_url = card.css(".base-card__full-link::attr(href)").get(default="").split('?')[0]
            
            # Temporary data to pass to the next stage
            item_data = {
                'title': card.css(".base-search-card__title::text").get(default="").strip(),
                'company': card.css(".base-search-card__subtitle a::text").get(default="").strip(),
                'location': card.css(".job-search-card__location::text").get(default="").strip(),
                'url': raw_url,
                'source': self.name,
                'posted_date': card.css("time::attr(datetime)").get(),
            }

            # SENIOR MOVE: Follow the link to the individual job page to get the description
            yield scrapy.Request(
                url=raw_url,
                callback=self.parse_job_details,
                meta={'item_data': item_data},
                priority=10 # Detail pages should be prioritized over finding new search results
            )

        # Pagination logic remains the same
        current_start = response.meta['start']
        next_start = current_start + 25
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

    def parse_job_details(self, response):
        """Detail Phase: Extract the full description and yield the final Item."""
        data = response.meta['item_data']
        
        # LinkedIn Guest View Description Selectors (Updated 2026)
        # We use .getall() and join to ensure we get all paragraphs
        desc_nodes = response.css(".show-more-less-html__markup *::text").getall()
        if not desc_nodes:
             desc_nodes = response.css(".description__text *::text").getall()
             
        full_description = " ".join([t.strip() for t in desc_nodes if t.strip()])

        # Finally yield the actual JobItem
        yield JobItem(
            title=data['title'],
            company=data['company'],
            location=data['location'],
            description=full_description or "Description extraction failed",
            url=data['url'],
            source=data['source'],
            posted_date=data['posted_date'],
            skills_raw=[]
        )