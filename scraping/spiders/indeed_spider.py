
from scraping.base_spider import BaseJobSpider
from scraping.items import JobItem
import scrapy
import urllib.parse

class IndeedSpider(BaseJobSpider):
    name = "indeed"

    @staticmethod
    def _canonical_job_url(url: str) -> str:
        parsed = urllib.parse.urlparse(url)
        qs = urllib.parse.parse_qs(parsed.query)
        jk = (qs.get("jk") or [None])[0]
        if jk:
            return f"{parsed.scheme}://{parsed.netloc}/viewjob?jk={jk}"
        return url.split("?")[0]

    async def start(self):
        """Standard pagination start logic using ScrapingBee for JS rendering."""
        for kw in self.config.keywords:
            query = urllib.parse.quote(kw)
            location = urllib.parse.quote(self.config.location)
            url = f"https://fr.indeed.com/jobs?q={query}&l={location}"
            
            yield scrapy.Request(
                url, 
                callback=self.parse,
                meta={
                    "use_scrapingbee": True, # Activates middleware
                    "render_js": "true",
                }
            )

    def parse(self, response):
        """Discovery Phase: Extract job cards and follow the links."""
        cards = response.css("div.job_seen_beacon")
        self.logger.info(f"🐝 ScrapingBee discovered {len(cards)} jobs on search page.")
        
        for card in cards:
            # Extract basic info from the search card
            title = card.css("h2.jobTitle span::text").get("").strip()
            company = card.css("[data-testid=company-name]::text").get("").strip()
            location = card.css("[data-testid=text-location]::text").get("").strip()
            
            # Reconstruct the absolute URL
            relative_url = card.css("h2.jobTitle a::attr(href)").get("")
            full_url = "https://fr.indeed.com" + relative_url
            
            # Temporary storage to pass to the next stage
            item_data = {
                'title': title,
                'company': company,
                'location': location,
                # Keep a stable canonical URL (jk-based) for deterministic job_id
                'url': self._canonical_job_url(full_url),
                'source': self.name,
            }

            # SENIOR MOVE: Follow the link to extract the full description
            # We MUST use ScrapingBee again because detail pages are dynamically loaded.
            yield scrapy.Request(
                url=full_url,
                callback=self.parse_job_details,
                meta={
                    "use_scrapingbee": True,
                    "render_js": "true",
                    "item_data": item_data,
                },
                priority=10 # Prioritize details over finding new search pages
            )

    def parse_job_details(self, response):
        """Detail Phase: Extract the full description and yield the final JobItem."""
        data = response.meta['item_data']
        
        # Indeed Detail Page Selectors (Common 2026 Classes)
        # We use .getall() and join to capture all text inside paragraphs and lists
        desc_nodes = response.css("#jobDescriptionText *::text").getall()
        
        # Fallback if the main ID changes
        if not desc_nodes:
            desc_nodes = response.css(".jobsearch-JobComponent-description *::text").getall()
            
        full_description = " ".join([t.strip() for t in desc_nodes if t.strip()])

        # Finally yield the actual compliant JobItem
        yield JobItem(
            title=data['title'],
            company=data['company'],
            location=data['location'],
            description=full_description or "Description extraction failed",
            url=self._canonical_job_url(response.url) or data['url'],
            source=data['source'],
            skills_raw=[] # Ready for Phase 4 NLP
        )