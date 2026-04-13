import hashlib
from dataclasses import dataclass, field
from typing import Optional, List

@dataclass
class JobItem:
    """
    The Standard Data Structure for all scraped jobs.
    Senior Note: We use None instead of "N/A" for optional fields to 
    map perfectly to SQL NULL values in the database later.
    """
    # Required Fields
    title: str
    company: str
    location: str
    description: str
    url: str
    source: str  # 'france-travail', 'google', etc.
    
    # Optional Fields (Default to None for Database compatibility)
    salary: Optional[str] = None
    contract_type: Optional[str] = None
    posted_date: Optional[str] = None
    skills_raw: List[str] = field(default_factory=list)

    # --- Deduplication ---
    # Must be a real dataclass field so Scrapy's ItemAdapter/pipelines can
    # read/write it (properties are not treated as supported fields).
    job_id: str = field(init=False)

    def __post_init__(self) -> None:
        self.job_id = hashlib.sha256(self.url.encode()).hexdigest()

    def to_dict(self):
        """Helper to convert to dict (including job_id)."""
        return self.__dict__.copy()