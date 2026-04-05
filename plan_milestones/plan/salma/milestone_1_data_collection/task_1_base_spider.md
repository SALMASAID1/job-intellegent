# Milestone 1 · Task 1 — BaseJobSpider & Project Init

**Owner:** Salma  
**Phase:** Phase 1 — Data Collection  
**Branch:** `salma`  
**Week(s):** W1-W2

---

## 🎯 Objective

Set up the Scrapy project skeleton and create an abstract base spider class that all source-specific spiders will extend.

---

## ✅ Prerequisites

- Python 3.11+ installed
- `pip install scrapy==2.11.*` done
- `.env` file created from `.env.example`

---

## 🛠️ Step-by-Step Implementation

### 1. Initialise Scrapy project
```bash
cd job-intelligent
scrapy startproject scraping scraping/  # if not already done
```

### 2. Create `scraping/base_spider.py`
```python
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import List
import scrapy

@dataclass
class SpiderConfig:
    keywords: List[str]
    location: str = "France"
    max_pages: int = 5

class BaseJobSpider(scrapy.Spider, ABC):
    """Abstract base class for all job scrapers."""
    SOURCE: str = ""

    def __init__(self, config: SpiderConfig | None = None, **kwargs):
        super().__init__(**kwargs)
        self.config = config or SpiderConfig(keywords=["data engineer"])

    @abstractmethod
    def start_requests(self):
        """Must yield scrapy.Request objects."""
        ...

    @abstractmethod
    def parse(self, response):
        """Must yield dicts or JobItem objects."""
        ...
```

### 3. Create `scraping/items.py`
```python
from dataclasses import dataclass, field
from typing import Optional
from datetime import datetime

@dataclass
class JobItem:
    title: str = ""
    company: str = ""
    location: str = ""
    description: str = ""
    url: str = ""
    source: str = ""
    salary_min: Optional[float] = None
    salary_max: Optional[float] = None
    skills: list = field(default_factory=list)
    scraped_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())
```

### 4. Run a quick smoke test
```bash
scrapy list  # should print available spiders (empty for now)
```

---

## 🔀 Git Commands

```bash
# Start work
git checkout salma
git pull origin salma
git pull origin main

git add scraping/base_spider.py scraping/items.py scraping/settings.py
git commit -m "feat(scraping): abstract BaseJobSpider and JobItem dataclass"


# Push & open PR if milestone complete
git push origin salma
```

---

## ✔️ Done Criteria

- [ ] `BaseJobSpider` exists with `@abstractmethod start_requests` and `parse`
- [ ] `JobItem` dataclass has all required fields
- [ ] `scrapy list` runs without errors
- [ ] Code pushed to `salma` branch

---

## 📝 Notes

Keep `settings.py` DOWNLOAD_DELAY = 2 globally. Individual spiders can override via `custom_settings`.
