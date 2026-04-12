# scraping/spiders/indeed_spider.py
from scraping.base_spider import BaseJobSpider
from scraping.items import JobItem
import scrapy
import urllib.parse

class IndeedSpider(BaseJobSpider):
    name = "indeed"
    SOURCE = "indeed"

    async def start(self):
        for kw in self.config.keywords:
            query = urllib.parse.quote(kw)
            location = urllib.parse.quote(self.config.location)
            url = f"https://fr.indeed.com/jobs?q={query}&l={location}"
            
            # This 'meta' tag triggers Playwright
            yield scrapy.Request(
                url, 
                callback=self.parse,
                meta={
                    "use_scrapingbee": True, # Activates the middleware
                    "render_js": "true", # Indeed needs JS to show jobs
                }
            )

    def parse(self, response):
        cards = response.css("div.job_seen_beacon")
        self.logger.info(f"🐝 ScrapingBee returned {len(cards)} jobs.")
        
        for card in cards:
            # COMPLIANCE FIX: Yield a JobItem object, not a dict
            yield JobItem(
                title=card.css("h2.jobTitle span::text").get("").strip(),
                company=card.css("[data-testid=company-name]::text").get("").strip(),
                location=card.css("[data-testid=text-location]::text").get("").strip(),
                description="See URL for full description", # FIX: Added required field
                url="https://fr.indeed.com" + (card.css("h2.jobTitle a::attr(href)").get("") or ""),
                source=self.name,
                # Optional fields handled by JobItem defaults
                skills_raw=[] 
            )

