import os
import json
from typing import Iterable, Union
import scrapy
from scraping.base_spider import BaseJobSpider, SpiderConfig
from scraping.items import JobItem

class FranceTravailSpider(BaseJobSpider):
    name = "france_travail"
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Constants from .env
        self.auth_url = os.getenv("FT_TOKEN_URL")
        self.api_url = os.getenv("FT_API_URL")
        self.client_id = os.getenv("FT_CLIENT_ID")
        self.client_secret = os.getenv("FT_CLIENT_SECRET")
        self.access_token = None

    def start_requests(self) -> Iterable[scrapy.Request]:
        """
        Phase 1: Authentication Handshake.
        Senior Fix: We append the 'realm' parameter to the URL as required by FT.
        """
        auth_url_with_realm = f"{self.auth_url}?realm=/partenaire"
        
        payload = {
            'grant_type': 'client_credentials',
            'client_id': self.client_id,
            'client_secret': self.client_secret,
            'scope': "api_offresdemploiv2 o2dsoffre"
        }
        
        self.logger.info("Requesting OAuth2 access token...")
        
        yield scrapy.FormRequest(
            url=auth_url_with_realm,
            formdata=payload,
            callback=self.after_auth,
            errback=self.handle_auth_error,
            # Senior Move: Don't ignore 400 errors, we want to read the body!
            meta={'handle_httpstatus_list': [400, 401, 403], 'priority': 10}
        )

    def handle_auth_error(self, failure):
        """Debug helper to see WHY the server said 400/Bad Request."""
        response = getattr(failure.value, 'response', None)
        if response:
            self.logger.error(f"AUTH FAILED [{response.status}]: {response.text}")
        else:
            self.logger.error(f"NETWORK ERROR: {failure}")

    def after_auth(self, response: scrapy.http.Response):
        """Callback: Process the token and start searching."""
        if response.status != 200:
            self.logger.error(f"Critical Auth Failure: {response.text}")
            return

        data = response.json()
        self.access_token = data.get('access_token')
        
        if not self.access_token:
            self.logger.error("No token found in successful response body.")
            return

        self.logger.info("Authentication successful. Starting job crawls...")

        # Start search for each keyword in parallel
        for keyword in self.config.keywords:
            yield self.make_search_request(keyword, page=0)

    def make_search_request(self, keyword: str, page: int) -> scrapy.Request:
        """Helper to construct the paginated API call."""
        start = page * 10
        end = start + 9
        
        headers = {
            'Authorization': f'Bearer {self.access_token}',
            'Accept': 'application/json'
        }
        
        # Build the search URL with 'motsCles' and 'range'
        url = f"{self.api_url}?motsCles={keyword}&range={start}-{end}"
        
        return scrapy.Request(
            url=url,
            headers=headers,
            callback=self.parse,
            meta={'keyword': keyword, 'page': page},
            dont_filter=True # Ensure we don't skip pages
        )

    def parse(self, response: scrapy.http.Response):
        """Phase 2: Data Extraction & Mapping."""
        # 206 means 'Partial Content', common for paginated APIs
        if response.status not in [200, 206]:
            self.logger.warning(f"Search failed for {response.url} with status {response.status}")
            return

        data = response.json()
        results = data.get('resultats', [])

        for job in results:
            # Senior Mapping: Use .get() chains to avoid KeyErrors
            item = JobItem(
                title=job.get('intitule', 'N/A'),
                company=job.get('entreprise', {}).get('nom', 'Confidential'),
                location=job.get('lieuTravail', {}).get('libelle', self.config.location),
                description=job.get('description', 'No description provided'),
                url=job.get('origineOffre', {}).get('urlOrigine', ''),
                source=self.name,
                contract_type=job.get('typeContrat'),
                posted_date=job.get('dateCreation'),
                salary=job.get('salaire', {}).get('libelle'),
                skills_raw=[s.get('libelle') for s in job.get('competences', [])]
            )
            yield item

        # Pagination logic
        current_page = response.meta['page']
        if results and len(results) >= 10 and current_page < (self.config.max_pages - 1):
            yield self.make_search_request(response.meta['keyword'], current_page + 1)