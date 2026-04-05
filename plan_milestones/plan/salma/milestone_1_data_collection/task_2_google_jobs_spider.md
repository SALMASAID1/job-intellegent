# Milestone 1 · Task 2 — Google Jobs Spider (OOP Refactor)

**Owner:** Salma  
**Phase:** Phase 1 — Data Collection  
**Branch:** `salma`  
**Week(s):** W1-W2

---

## 🎯 Objective

Refactor the existing `google_job_spider.py` to extend `BaseJobSpider` and add keyword injection.

---

## ✅ Prerequisites

- Task 1 complete (`BaseJobSpider` in place)
- Existing spider tested in `tests/google-jobs-test/`

---

## 🛠️ Step-by-Step Implementation

### 1. Refactor `scraping/spiders/google_jobs_spider.py`
```python
from scraping.base_spider import BaseJobSpider
import scrapy, urllib.parse

class GoogleJobsSpider(BaseJobSpider):
    name = "google_jobs"
    SOURCE = "google_jobs"
    BASE = "https://www.google.com/search?q={q}&ibp=htl;jobs&hl=fr"

    def start_requests(self):
        for kw in self.config.keywords:
            q = urllib.parse.quote(f"{kw} emploi {self.config.location}")
            yield scrapy.Request(
                self.BASE.format(q=q),
                callback=self.parse,
                meta={"keyword": kw},
                headers={"Accept-Language": "fr-FR,fr;q=0.9"}
            )

    def parse(self, response):
        for card in response.css("div[data-ved] li"):
            yield {
                "title":    card.css("h2::text, [class*=title]::text").get("").strip(),
                "company":  card.css("[class*=company]::text").get("").strip(),
                "location": card.css("[class*=location]::text").get("").strip(),
                "source":   self.SOURCE,
            }
```

### 2. Test the refactored spider
```bash
scrapy crawl google_jobs -a keywords="data engineer,data scientist" \
    -o tests/output/google_jobs_test.json
```

### 3. Verify output matches existing fixture
```bash
python -c "import json; d=json.load(open('tests/output/google_jobs_test.json')); print(len(d), 'jobs found')"
```

---

## 🔀 Git Commands

```bash
# Start work
git checkout salma
git pull origin salma
git pull origin main

git add scraping/spiders/google_jobs_spider.py
git commit -m "feat(scraping): refactor GoogleJobsSpider to extend BaseJobSpider"


# Push & open PR if milestone complete
git push origin salma
```

---

## ✔️ Done Criteria

- [ ] Spider extends `BaseJobSpider`
- [ ] Accepts `keywords` argument
- [ ] Returns correctly structured dicts
- [ ] At least 20 jobs in test output

---

## 📝 Notes

Compare output with existing `google_jobs_output.json` fixture to ensure no regression.
