import json
from typing import Iterable, Dict, Any
import scrapy
from scraping.base_spider import BaseJobSpider,SpiderConfig
from scraping.items import JobItem

class FranceTravailSpider(BaseJobSpider):
    """
    France Travail (Pôle Emploi) Official API Spider.
    Senior Note: This implements a two-stage OAuth2 flow before 
    data extraction begins.
    """
    name = "france_travail"

    def __init__(self, *args, **kwargs):
        config = SpiderConfig(is_api=True)
        super().__init__(config=config,*args, **kwargs)
        # Initialize placeholders as None
        self.access_token = None
        self.auth_url = None
        self.api_url = None
        self.client_id = None
        self.client_secret = None

    async def start(self):
        """
        Stage 1: Onboarding & Handshake.
        Senior Move: We pull settings here because they are now 
        guaranteed to be available.
        """
        self.auth_url = self.settings.get("FT_TOKEN_URL")
        self.api_url = self.settings.get("FT_API_URL")
        self.client_id = self.settings.get("FT_CLIENT_ID")
        self.client_secret = self.settings.get("FT_CLIENT_SECRET")

        if not all([self.client_id, self.client_secret, self.auth_url]):
            self.logger.error("France Travail credentials missing in settings/env!")
            return

        auth_url_with_realm = f"{self.auth_url}?realm=/partenaire"
        
        payload = {
            'grant_type': 'client_credentials',
            'client_id': self.client_id,
            'client_secret': self.client_secret,
            'scope': "api_offresdemploiv2 o2dsoffre"
        }

        self.logger.info("Requesting OAuth2 token...")
        
        yield scrapy.FormRequest(
            url=auth_url_with_realm,
            formdata=payload,
            callback=self.after_auth,
            priority=100 
        )
    def after_auth(self, response):
        """Callback to handle the token response."""
        if response.status != 200:
            self.logger.error(f"Auth Failed: {response.text}")
            return

        token_data = response.json()
        self.access_token = token_data.get('access_token')
        
        self.logger.info("Authentication Successful. Dispatching search requests...")

        # Stage 2: Parallel Keyword Search
        for keyword in self.config.keywords:
            yield self._make_search_request(keyword, page=0)

    def _make_search_request(self, keyword: str, page: int) -> scrapy.Request:
        """Encapsulated helper to build paginated API requests."""
        # FT uses 'range' (0-9, 10-19...) rather than simple page numbers
        start = page * 10
        end = start + 9
        
        headers = {
            'Authorization': f'Bearer {self.access_token}',
            'Accept': 'application/json'
        }
        
        # We use 'motsCles' for keyword search as per FT documentation
        url = f"{self.api_url}?motsCles={keyword}&range={start}-{end}"
        
        return scrapy.Request(
            url=url,
            headers=headers,
            callback=self.parse,
            meta={'keyword': keyword, 'page': page},
            dont_filter=True
        )

    def parse(self, response):
        """Stage 3: Extract and map JSON to our standardized JobItem."""
        # status 206 means 'Partial Content', which is FT's way of saying 'Here is one page'
        if response.status not in [200, 206]:
            self.logger.warning(f"Search failed for {response.meta['keyword']} (Status: {response.status})")
            return

        data = response.json()
        # FT returns an empty body or 'resultats' key
        job_list = data.get('resultats', [])

        self.logger.info(f"Processing {len(job_list)} jobs for '{response.meta['keyword']}' (Page {response.meta['page']})")

        for job in job_list:
            yield JobItem(
                title=job.get('intitule', 'N/A'),
                company=job.get('entreprise', {}).get('nom', 'Confidentiel'),
                location=job.get('lieuTravail', {}).get('libelle', self.config.location),
                description=job.get('description', 'Non fournie'),
                url=job.get('origineOffre', {}).get('urlOrigine', ''),
                source=self.name,
                contract_type=job.get('typeContrat'),
                posted_date=job.get('dateCreation'),
                salary=job.get('salaire', {}).get('libelle'),
                # Senior transformation: Flattening nested skills
                skills_raw=[s.get('libelle') for s in job.get('competences', [])]
            )

        # Pagination Logic
        current_page = response.meta['page']
        if len(job_list) >= 10 and current_page < (self.config.max_pages - 1):
            yield self._make_search_request(response.meta['keyword'], current_page + 1)