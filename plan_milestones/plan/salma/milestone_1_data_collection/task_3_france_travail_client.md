# Milestone 1 · Task 3 — France-Travail API Client

**Owner:** Salma  
**Phase:** Phase 1 — Data Collection  
**Branch:** `salma`  
**Week(s):** W2-W3

---

## 🎯 Objective

Implement an authenticated Python client for the France-Travail Offres d'emploi REST API (completely free, no scraping needed).

---

## ✅ Prerequisites

- Register at https://francetravail.io/data/api
- Create an application, get `CLIENT_ID` and `CLIENT_SECRET`
- Add them to `.env`

---

## 🛠️ Step-by-Step Implementation

### 1. Register & get credentials
Go to https://francetravail.io > Mon espace > Créer une application  
Scope needed: `api_offresdemploiv2 o2dsoffre`

### 2. Create `scraping/clients/france_travail_client.py`
```python
import os, requests
from dataclasses import dataclass
from typing import List, Dict

@dataclass
class FranceTravailConfig:
    client_id: str = os.getenv("FT_CLIENT_ID", "")
    client_secret: str = os.getenv("FT_CLIENT_SECRET", "")
    token_url: str = "https://entreprise.francetravail.fr/connexion/oauth2/access_token"
    api_url: str = "https://api.francetravail.io/partenaire/offresdemploi/v2/offres/search"

class FranceTravailClient:
    def __init__(self, config: FranceTravailConfig | None = None):
        self._cfg = config or FranceTravailConfig()
        self._token: str | None = None

    def _authenticate(self) -> None:
        r = requests.post(self._cfg.token_url, data={
            "grant_type": "client_credentials",
            "client_id": self._cfg.client_id,
            "client_secret": self._cfg.client_secret,
            "scope": "api_offresdemploiv2 o2dsoffre",
        })
        r.raise_for_status()
        self._token = r.json()["access_token"]

    def search(self, keyword: str, max_results: int = 150) -> List[Dict]:
        if not self._token:
            self._authenticate()
        r = requests.get(self._cfg.api_url,
            headers={"Authorization": f"Bearer {self._token}"},
            params={"motsCles": keyword, "range": f"0-{max_results - 1}"},
            timeout=15
        )
        r.raise_for_status()
        return r.json().get("resultats", [])
```

### 3. Smoke test
```bash
python -c "
from scraping.clients.france_travail_client import FranceTravailClient
c = FranceTravailClient()
jobs = c.search('data engineer')
print(f'{len(jobs)} jobs returned')
print(jobs[0].get('intitule'))
"
```

---

## 🔀 Git Commands

```bash
# Start work
git checkout salma
git pull origin salma
git pull origin main

git add scraping/clients/
git commit -m "feat(scraping): FranceTravailClient with OAuth2 authentication"


# Push & open PR if milestone complete
git push origin salma
```

---

## ✔️ Done Criteria

- [ ] `FranceTravailClient.search()` returns at least 10 results
- [ ] Credentials stored only in `.env`, never committed
- [ ] `.gitignore` includes `.env`

---

## 📝 Notes

France-Travail is the most legally safe data source. Prioritise it as the primary source.
