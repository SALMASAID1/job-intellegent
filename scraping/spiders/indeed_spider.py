# scraping/spiders/indeed_spider.py
from scraping.base_spider import BaseJobSpider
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
                    "playwright": True,
                    "playwright_include_page": True, # Gives you access to the page object
                }
            )

    async def parse(self, response):
        # Access the Playwright page to perform 'human' actions like scrolling
        page = response.meta["playwright_page"]
        
        # Human behavior: Scroll down to trigger lazy loading
        await page.evaluate("window.scrollBy(0, document.body.scrollHeight)")
        
        # Now use your existing CSS selectors
        cards = response.css("div.job_seen_beacon")
        self.logger.info(f"Successfully bypassed 403! Found {len(cards)} jobs.")

        for card in cards:
            yield {
                "title":    card.css("h2.jobTitle span::text").get("").strip(),
                "company":  card.css("[data-testid=company-name]::text").get("").strip(),
                "location": card.css("[data-testid=text-location]::text").get("").strip(),
                "url":      "https://fr.indeed.com" + (card.css("h2.jobTitle a::attr(href)").get("") or ""),
                "source":   self.SOURCE,
            }
        
        await page.close()