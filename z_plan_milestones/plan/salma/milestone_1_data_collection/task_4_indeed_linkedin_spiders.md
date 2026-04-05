# Milestone 1 · Task 4 — Indeed & LinkedIn Spiders

**Owner:** Salma  
**Phase:** Phase 1 — Data Collection  
**Branch:** `salma`  
**Week(s):** W3-W4

---

## 🎯 Objective

Implement two additional spiders for Indeed (HTML scraping) and LinkedIn (public job search page), both extending BaseJobSpider.

---

## ✅ Prerequisites

- Task 1 complete
- Proxy middleware from Task 5 (can run without it initially)

---

## 🛠️ Step-by-Step Implementation

### 1. `scraping/spiders/indeed_spider.py`
```python
from scraping.base_spider import BaseJobSpider
import scrapy, urllib.parse

class IndeedSpider(BaseJobSpider):
    name = "indeed"
    SOURCE = "indeed"
    custom_settings = {
        "DOWNLOAD_DELAY": 3,
        "RANDOMIZE_DOWNLOAD_DELAY": True,
        "CONCURRENT_REQUESTS": 1,
    }

    def start_requests(self):
        for kw in self.config.keywords:
            url = (f"https://fr.indeed.com/jobs?q={urllib.parse.quote(kw)}"
                   f"&l={urllib.parse.quote(self.config.location)}")
            yield scrapy.Request(url, callback=self.parse)

    def parse(self, response):
        for card in response.css("div.job_seen_beacon"):
            yield {
                "title":   card.css("h2.jobTitle span::text").get("").strip(),
                "company": card.css("[data-testid=company-name]::text").get("").strip(),
                "location":card.css("[data-testid=text-location]::text").get("").strip(),
                "url":     "https://fr.indeed.com" + card.css("h2.jobTitle a::attr(href)").get(""),
                "source":  self.SOURCE,
            }
```

### 2. `scraping/spiders/linkedin_spider.py`
```python
from scraping.base_spider import BaseJobSpider
import scrapy, urllib.parse

class LinkedInSpider(BaseJobSpider):
    name = "linkedin"
    SOURCE = "linkedin"
    custom_settings = {
        "DOWNLOAD_DELAY": 4,
        "RANDOMIZE_DOWNLOAD_DELAY": True,
        "CONCURRENT_REQUESTS": 1,
    }

    def start_requests(self):
        for kw in self.config.keywords:
            url = ("https://www.linkedin.com/jobs/search/?"
                   f"keywords={urllib.parse.quote(kw)}"
                   f"&location={urllib.parse.quote(self.config.location)}")
            yield scrapy.Request(url, callback=self.parse,
                                 headers={"Accept-Language": "en-US,en;q=0.9"})

    def parse(self, response):
        for card in response.css("div.base-card"):
            yield {
                "title":   card.css("h3.base-search-card__title::text").get("").strip(),
                "company": card.css("h4 a::text").get("").strip(),
                "location":card.css("span.job-search-card__location::text").get("").strip(),
                "source":  self.SOURCE,
            }
```

### 3. Test both spiders
```bash
scrapy crawl indeed -o tests/output/indeed_test.json
scrapy crawl linkedin -o tests/output/linkedin_test.json
```

---

## 🔀 Git Commands

```bash
# Start work
git checkout salma
git pull origin salma
git pull origin main

git add scraping/spiders/indeed_spider.py scraping/spiders/linkedin_spider.py
git commit -m "feat(scraping): Indeed and LinkedIn spiders extending BaseJobSpider"


# Push & open PR if milestone complete
git push origin salma
```

---

## ✔️ Done Criteria

- [ ] Both spiders return structured dicts
- [ ] DOWNLOAD_DELAY correctly set per spider
- [ ] No login required (public pages only for LinkedIn)

---

## 📝 Notes

If LinkedIn blocks requests, fall back to SerpAPI Google Jobs with `engine=google_jobs` — it aggregates LinkedIn listings.
