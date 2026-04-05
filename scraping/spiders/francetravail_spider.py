import json
import os
from typing import Iterable
import scrapy
from scraping.base_spider import BaseJobSpider, SpiderConfig
from scraping.items import JobItem

class FranceTravailSpider(BaseJobSpider):
    name = "france_travail"
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Pull API-specific constants from our .env via the standard naming
        self.auth_url = os.getenv("FT_TOKEN_URL")
        self.api_url = os.getenv("FT_API_URL")
        self.client_id = os.getenv("FT_CLIENT_ID")
        self.client_secret = os.getenv("FT_CLIENT_SECRET")
        self.access_token = None

    def start_requests(self) -> Iterable[scrapy.Request]:
        """
        Senior Move: We start by requesting the OAuth2 Token. 
        We don't start the search until we have the 'key' to the door.
        """
        payload = {
            'grant_type': 'client_credentials',
            'client_id': self.client_id,
            'client_secret': self.client_secret,
            'scope': "api_offresdemploiv2 o2dsoffre"
        }
        
        yield scrapy.FormRequest(
            url=self.auth_url,
            formdata=payload,
            callback=self.after_auth,
            errback=self.handle_error,
            meta={'priority': 10} # High priority: get the token first!
        )

    def after_auth(self, response):
        """Callback after receiving the Bearer token."""
        data = response.json()
        self.access_token = data.get('access_token')
        self.logger.info("Successfully authenticated with France-Travail API.")

        # Now, for every keyword in our config, start a search
        for keyword in self.config.keywords:
            yield self.make_search_request(keyword, page=0)

    def make_search_request(self, keyword: str, page: int):
        """Helper to build the paginated API request."""
        # France Travail uses 'range' (e.g., 0-9, 10-19)
        start = page * 10
        end = start + 9
        
        headers = {
            'Authorization': f'Bearer {self.access_token}',
            'Accept': 'application/json'
        }
        params = {
            'motsCles': keyword,
            'range': f"{start}-{end}"
        }
        
        # Build URL with query params
        url = f"{self.api_url}?motsCles={keyword}&range={start}-{end}"
        
        return scrapy.Request(
            url=url,
            headers=headers,
            callback=self.parse,
            meta={'keyword': keyword, 'page': page}
        )

    def parse(self, response):
        """The Mapping Logic: API JSON -> JobItem."""
        # France-Travail returns 200 or 206 (Partial Content)
        if response.status not in [200, 206]:
            self.logger.error(f"Failed to fetch data: {response.status}")
            return

        data = response.json()
        results = data.get('resultats', [])

        for job in results:
            # Senior Mapping: Safely extract nested data
            item = JobItem(
                title=job.get('intitule', 'N/A'),
                company=job.get('entreprise', {}).get('nom', 'Private'),
                location=job.get('lieuTravail', {}).get('libelle', self.config.location),
                description=job.get('description', ''),
                url=job.get('origineOffre', {}).get('urlOrigine', ''),
                source=self.name,
                contract_type=job.get('typeContrat'),
                posted_date=job.get('dateCreation')
            )
            yield item

        # Pagination Logic: If we found results and haven't hit max_pages, keep going
        current_page = response.meta['page']
        if results and current_page < self.config.max_pages - 1:
            yield self.make_search_request(response.meta['keyword'], current_page + 1)

    def handle_error(self, failure):
        self.logger.error(f"Request failed: {failure.value}")