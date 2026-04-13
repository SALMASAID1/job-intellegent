import os
import logging
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import List, Optional

import scrapy
from dotenv import load_dotenv

load_dotenv()

@dataclass
class SpiderConfig:
    """
    Data Transfer Object (DTO) for Spider Configuration.
    Decouples the environment variables from the Spider logic.
    """
    keywords: List[str] = field(default_factory=lambda: [
        k.strip() for k in os.getenv("SCRAPING_KEYWORDS", "data engineer").split(",")
    ])
    location: str = os.getenv("SCRAPING_LOCATION", "France")
    max_pages: int = int(os.getenv("SCRAPING_MAX_PAGES", 5))
    output_dir: str = os.getenv("SCRAPING_OUTPUT_DIR", "data/raw")
    
    api_key: str = os.getenv("SERPAPI_API_KEY", "")
    is_api : bool = False

    ft_client_id: str = os.getenv("FT_CLIENT_ID", "")
    ft_client_secret: str = os.getenv("FT_CLIENT_SECRET", "") 

    # ScrapyBee Key API
    scrapingbee_api_key: str = os.getenv("SCRAPINGBEE_API_KEY", "")

    def __post_init__(self):
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir, exist_ok=True)
            logging.info(f"Created output directory: {self.output_dir}")

class BaseJobSpider(scrapy.Spider, ABC):
    name: str = "base_job_spider"

    def __init__(self, config: Optional[SpiderConfig] = None, *args, **kwargs):
        super(BaseJobSpider, self).__init__(*args, **kwargs)
        self.config = config or SpiderConfig()
        
        self.logger.info(
            f" Initializing {self.name} | Keywords: {self.config.keywords} | Loc: {self.config.location}"
        )

    @abstractmethod
    async def start(self):
        """
        Modern Scrapy 2.13+ entry point. 
        Replaces the deprecated start_requests.
        """
        pass

    @abstractmethod
    def parse(self, response):
        """
        Every spider MUST define its extraction logic.
        Should always yield a JobItem.
        """
        pass

    def get_output_path(self, keyword: str) -> str:
        """Helper to standardize naming conventions for raw data."""
        filename = f"{self.name}_{keyword.replace(' ', '_')}.json"
        return os.path.join(self.config.output_dir, filename)