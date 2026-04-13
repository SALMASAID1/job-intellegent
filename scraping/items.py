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
    
    # --- The Senior Addition: Deduplication ---
    @property
    def job_id(self) -> str:
        """
        Generates a unique deterministic ID based on the URL.
        Prevents us from saving the same job twice in the database.
        """
        return hashlib.sha256(self.url.encode()).hexdigest()

    def to_dict(self):
        """Helper to convert to dict and include the computed job_id."""
        data = self.__dict__.copy()
        data['job_id'] = self.job_id
        return data