import os
import logging
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import List, Optional

import scrapy
from dotenv import load_dotenv

# Load environment variables at the module level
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

    serp_api: str = os.getenv("SERPAPI_API_KEY", "")

    def __post_init__(self):
        """Senior Move: Ensure the environment is ready before the spider starts."""
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir, exist_ok=True)
            logging.info(f"Created output directory: {self.output_dir}")

class BaseJobSpider(scrapy.Spider, ABC):
    """
    The Foundation Class for the Job Intelligent Scraping Engine.
    Inherits from ABC to enforce the 'contract' on all subclasses.
    """
    
    # Scrapy-specific attribute
    name: str = "base_job_spider"

    def __init__(self, config: Optional[SpiderConfig] = None, *args, **kwargs):
        """
        Constructor with Dependency Injection.
        If no config is provided, it defaults to the .env values.
        """
        super(BaseJobSpider, self).__init__(*args, **kwargs)
        self.config = config or SpiderConfig()
        
        # Log the starting parameters for traceability
        self.logger.info(
            f"Initializing {self.name} with keywords: {self.config.keywords} "
            f"in {self.config.location} (Max Pages: {self.config.max_pages})"
        )

    @abstractmethod
    def start_requests(self):
        """
        Every spider MUST define its entry point.
        Senior Note: This is where we handle Authentication or initial URL construction.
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