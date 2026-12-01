import json
import urllib.parse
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
    # OAuth errors are meaningful configuration failures.  Without this,
    # Scrapy's HttpErrorMiddleware discards the 400 response before after_auth
    # can report its body, and Airflow misleadingly marks the task successful.
    handle_httpstatus_list = [400, 401, 403]

    def __init__(self, *args, **kwargs):
        config = SpiderConfig(is_api=True)
        super().__init__(config=config,*args, **kwargs)
        # Initialize placeholders as None
        self.access_token = None
        self.auth_url = None
        self.api_url = None
        self.client_id = None
        self.client_secret = None
        self.scope = None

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
        self.scope = self.settings.get("FT_SCOPE") or "api_offresdemploiv2 o2dsoffre"

        if not all([self.client_id, self.client_secret, self.auth_url]):
            self.logger.error("France Travail credentials missing in settings/env!")
            return

        auth_url_with_realm = (
            self.auth_url
            if "realm=" in self.auth_url
            else f"{self.auth_url}?realm=/partenaire"
        )
        
        payload = {
            'grant_type': 'client_credentials',
            'client_id': self.client_id,
            'client_secret': self.client_secret,
            'scope': self.scope,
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
            # Never include credentials in logs, but surface the provider's
            # useful error description in the Airflow task log.
            try:
                error = response.json().get("error_description") or response.json().get("error")
            except ValueError:
                error = response.text[:300]
            self.logger.error(
                "France Travail OAuth failed (HTTP %s): %s. "
                "Check FT_CLIENT_ID, FT_CLIENT_SECRET and FT_SCOPE in .env.",
                response.status,
                error or "no error details returned",
            )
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
        query = urllib.parse.urlencode({
            "motsCles": keyword,
            "range": f"{start}-{end}",
        })
        url = f"{self.api_url}?{query}"
        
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
            offer_id = job.get("id", "")
            job_url = job.get("origineOffre", {}).get("urlOrigine") or (
                f"https://candidat.francetravail.fr/offres/recherche/detail/{offer_id}"
                if offer_id else ""
            )
            yield JobItem(
                title=job.get('intitule', 'N/A'),
                company=job.get('entreprise', {}).get('nom', 'Confidentiel'),
                location=job.get('lieuTravail', {}).get('libelle', self.config.location),
                description=job.get('description', 'Non fournie'),
                # Most API offers have no origineOffre.urlOrigine.  A stable
                # official detail URL prevents every such offer from sharing
                # the same empty-string job_id in PostgreSQL.
                url=job_url,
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
