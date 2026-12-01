
from scraping.base_spider import BaseJobSpider
from scraping.items import JobItem
import scrapy
import urllib.parse

class IndeedSpider(BaseJobSpider):
    name = "indeed"
    # ScrapingBee places its API key in the request URL.  Accepting error
    # responses lets us log a safe status message ourselves instead of
    # Scrapy's HttpErrorMiddleware logging the complete proxy URL.
    handle_httpstatus_all = True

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
        if response.status != 200:
            self.logger.error("Indeed search request failed with HTTP %s", response.status)
            return

        cards = response.css("div.job_seen_beacon")
        self.logger.info(f"🐝 ScrapingBee discovered {len(cards)} jobs on search page.")
        
        for card in cards:
            # Extract basic info from the search card
            # Indeed's markup changed: the job link is now usually
            # ``a.jcs-JobTitle`` (not an anchor below ``h2.jobTitle``).
            # Keep the former selector as a fallback for older pages.
            title_nodes = (
                card.css("a.jcs-JobTitle ::text").getall()
                or card.css("a.jcs-JobTitle::text").getall()
                or card.css(".jobTitle ::text").getall()
                or card.css("h2.jobTitle span::text").getall()
            )
            title = " ".join(text.strip() for text in title_nodes if text.strip())
            company = card.css("[data-testid=company-name]::text").get("").strip()
            location = card.css("[data-testid=text-location]::text").get("").strip()
            
            # ``urljoin`` handles both the current relative links and future
            # absolute links.  The previous string concatenation turned an
            # absent/changed selector into https://fr.indeed.com, yielding no
            # job details and therefore no items.
            relative_url = (
                card.css("a.jcs-JobTitle::attr(href)").get()
                or card.css(".jobTitle a::attr(href)").get()
                or card.css("h2.jobTitle a::attr(href)").get()
            )
            if not relative_url:
                self.logger.warning("Skipping Indeed card without a job URL: %r", title)
                continue

            # response.url is the ScrapingBee proxy URL at this point, not
            # the Indeed page.  Joining from it generated invalid
            # app.scrapingbee.com/rc/clk detail URLs.
            full_url = urllib.parse.urljoin("https://fr.indeed.com", relative_url)
            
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

        if response.status != 200:
            self.logger.warning(
                "Indeed detail request failed with HTTP %s for job %r",
                response.status,
                data["title"],
            )
            return
        
        # Indeed Detail Page Selectors (Common 2026 Classes)
        # We use .getall() and join to capture all text inside paragraphs and lists
        desc_nodes = response.css("#jobDescriptionText *::text").getall()
        
        # Fallback if the main ID changes
        if not desc_nodes:
            desc_nodes = response.css(".jobsearch-JobComponent-description *::text").getall()
            
        full_description = " ".join([t.strip() for t in desc_nodes if t.strip()])

        # Avoid using the ScrapingBee proxy URL as the canonical job URL
        if "scrapingbee.com" in response.url:
            job_url = data["url"]
        else:
            job_url = self._canonical_job_url(response.url) or data["url"]

        # Finally yield the actual compliant JobItem
        yield JobItem(
            title=data['title'],
            company=data['company'],
            location=data['location'],
            description=full_description or "Description extraction failed",
            url=job_url,
            source=data['source'],
            skills_raw=[] # Ready for Phase 4 NLP
        )
