# Milestone 1 · Task 5 — Proxy & User-Agent Middleware

**Owner:** Salma  
**Phase:** Phase 1 — Data Collection  
**Branch:** `salma`  
**Week(s):** W3

---

## 🎯 Objective

Implement proxy rotation and random user-agent injection as Scrapy middlewares to reduce blocking risk.

---

## ✅ Prerequisites

- Free proxies from https://free-proxy-list.net/ (or use Tor locally)
- `fake-useragent` library installed

---

## 🛠️ Step-by-Step Implementation

### 1. Install dependency
```bash
pip install fake-useragent
```

### 2. `scraping/middlewares/useragent_middleware.py`
```python
from fake_useragent import UserAgent

class RandomUserAgentMiddleware:
    def __init__(self):
        self.ua = UserAgent()

    @classmethod
    def from_crawler(cls, crawler):
        return cls()

    def process_request(self, request, spider):
        request.headers["User-Agent"] = self.ua.random
```

### 3. `scraping/middlewares/proxy_middleware.py`
```python
import random

class ProxyRotatorMiddleware:
    PROXIES = [
        # Add free proxies here, or load from env
        # "http://ip:port",
    ]

    def process_request(self, request, spider):
        if self.PROXIES:
            request.meta["proxy"] = random.choice(self.PROXIES)
```

### 4. Register in `scraping/settings.py`
```python
DOWNLOADER_MIDDLEWARES = {
    "scraping.middlewares.useragent_middleware.RandomUserAgentMiddleware": 400,
    "scraping.middlewares.proxy_middleware.ProxyRotatorMiddleware": 410,
}
```

---

## 🔀 Git Commands

```bash
# Start work
git checkout salma
git pull origin salma
git pull origin main

git add scraping/middlewares/ scraping/settings.py
git commit -m "feat(scraping): proxy rotation and random user-agent middleware"


# Push & open PR if milestone complete
git push origin salma
```

---

## ✔️ Done Criteria

- [ ] Middleware classes registered in settings
- [ ] Each request gets a different User-Agent header
- [ ] Spider still returns valid results

---

## 📝 Notes

Free proxies are often unstable. For academic testing without proxies, set DOWNLOAD_DELAY=5 instead.
