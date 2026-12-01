# How to Run StageRadar — Step-by-Step Guide

This guide explains how to set up, populate, and run the entire **StageRadar** platform, based directly on the project's configuration and source code.

---

## 1. Architecture Overview

StageRadar consists of the following components:

| Component | Location | Port | Purpose |
| :--- | :--- | :--- | :--- |
| **PostgreSQL 16** | `database/` (`init_db.sql`) | `5432` | Primary database (`stage_radar`) with GIN indexes for skills |
| **FastAPI Backend** | `api/` (`api/main.py`) | `8000` | Auth, CV parsing, job search, profile CRUD, and FAISS recommendations |
| **React + Vite Web UI** | `web/` | `5173` | Single Page Application (runs locally via Node.js, not in Docker) |
| **Scrapy Worker** | `scraping/` & `processing/` | — | Spiders (`france_travail`, `indeed`, `linkedin`, `google_jobs`) + NLP pipeline |
| **Recommendation Engine** | `recommendation/` | — | `BertEncoder` (`paraphrase-multilingual-MiniLM-L12-v2`) + `FAISSIndex` |
| **Apache Airflow** | `airflow/dags/` | `8080` | Optional scheduled orchestration (`scraping_dag`, `etl_dag`) |
| **pgAdmin** | `docker-compose.yml` | `5050` | Optional PostgreSQL web UI |
| **Nginx** | `docker/nginx.conf` | `80` | Optional reverse proxy (`production` profile) |
| **Power BI** | `dashboard/` | — | `JobIntelligent.pbix` + `dashboard/queries/powerbi_queries.sql` |

---

## 2. Prerequisites

- **Docker** (24.0+) & **Docker Compose** (2.20+)
- **Node.js** (20+) & `npm` (for the `web/` frontend)
- **Python** (3.11+) (needed if running locally without Docker, running ETL/embeddings/tests on the host, or running spiders locally)
- **Optional API Keys**:
  - `GEMINI_API_KEY` / `VITE_GEMINI_API_KEY` (Google AI Studio) — AI resume parsing & browser match analysis (falls back to regex/local scoring if omitted)
  - `FT_CLIENT_ID` / `FT_CLIENT_SECRET` — France Travail API spider (`france_travail`)
  - `SCRAPINGBEE_API_KEY` — Indeed spider (`indeed`)
  - `SERPAPI_API_KEY` — Google Jobs spider (`google_jobs`)

---

## 3. Environment Configuration

1. If `.env` does not exist yet in the project root, copy `.env.example`:
   - **PowerShell (Windows):**
     ```powershell
     Copy-Item .env.example .env
     ```
   - **Bash (Linux/macOS):**
     ```bash
     cp .env.example .env
     ```

2. Review `.env` and set any needed values (`DB_PASSWORD`, `FT_CLIENT_ID`, `FT_CLIENT_SECRET`, `GEMINI_API_KEY`, etc.).

3. **Important environment variable notes from the codebase:**
   - **CORS (`api/main.py`):** FastAPI reads `CORS_ORIGINS` (default `http://localhost:5173`), not `API_CORS_ORIGINS` from `.env.example`. Make sure `.env` includes:
     ```env
     CORS_ORIGINS=http://localhost:5173,http://localhost:3000
     ```
   - **JWT Secret (`api/security.py`):** Auth reads `AUTH_SECRET_KEY` (default `dev-secret-change-me`), whereas `.env.example` defines `API_SECRET_KEY`. Set `AUTH_SECRET_KEY` in `.env` for production use.
   - **Frontend Gemini Key (`web/vite.config.js`, `web/src/services/geminiService.js`):** Vite reads env vars from `web/` (not the repo root) and looks for `import.meta.env.VITE_GEMINI_API_KEY`. If you want Gemini match explanations in the UI, create `web/.env`:
     ```env
     VITE_GEMINI_API_KEY=your_gemini_api_key_here
     ```
     (If omitted, the frontend automatically falls back to local skill-overlap scoring.)

---

## 4. Recommended Way to Run (Docker Backend + Local Frontend)

### Step 1: Start PostgreSQL, FastAPI, and pgAdmin

From the project root (`StageRadar/`):

```powershell
docker compose up -d --build
```

This starts the default services in `docker-compose.yml`:
- `sr_postgres` (`localhost:5432`, automatically initialized with `database/migrations/init_db.sql`)
- `sr_api` (`http://localhost:8000`, Swagger UI at `http://localhost:8000/docs`, health check at `http://localhost:8000/health`)
- `sr_pgadmin` (`http://localhost:5050`, default login `admin@example.com` / `admin`)

> **Note:** On first build, `docker/Dockerfile.api` downloads the BERT model (`paraphrase-multilingual-MiniLM-L12-v2`, ~400 MB) into the image layer, so the first build may take a few minutes.

---

### Step 2: Populate the Database with Job Offers

Initially, PostgreSQL has the schema from `database/migrations/init_db.sql`, but `job_offers` is empty. You can populate it using **either** the pre-scraped sample JSON files **or** live spiders.

#### Option A — Load the existing sample scraped data (fastest)

Sample JSON files already exist in `scraping/data/raw/` (`france_travail/` and `indeed/`). Run the ETL pipeline against them:

- **Using a local Python environment** (ensure `DATABASE_URL` in `.env` points to `localhost:5432` and dependencies are installed):
  ```powershell
  python -m database.etl.etl_pipeline --data-dir scraping/data/raw
  ```

#### Option B — Run live Scrapy spiders via Docker Worker

Spiders clean items, extract skills via spaCy, save raw JSON, and upsert directly into PostgreSQL (`PostgresPipeline`):

```powershell
# France Travail (requires FT_CLIENT_ID and FT_CLIENT_SECRET in .env)
docker compose run --rm worker scrapy crawl france_travail

# LinkedIn (public guest job search endpoint)
docker compose run --rm worker scrapy crawl linkedin

# Indeed (requires SCRAPINGBEE_API_KEY in .env)
docker compose run --rm worker scrapy crawl indeed

# Google Jobs (requires SERPAPI_API_KEY in .env)
docker compose run --rm worker scrapy crawl google_jobs
```

---

### Step 3: Build the BERT + FAISS Recommendation Index

The `/api/v1/recommend` endpoint requires `data/embeddings/faiss.index` and `data/embeddings/job_ids.npy`. Without them, `/api/v1/recommend` returns HTTP `503` (and the UI falls back to `/api/v1/jobs/?limit=5`).

Because the `api` Docker service mounts a named Docker volume (`embeddings_data:/app/data/embeddings`), generate the embeddings **inside the running `api` container** so the API immediately sees them:

```powershell
docker compose exec api python -m recommendation.embeddings.embedding_generator
```

This reads all jobs with descriptions from PostgreSQL, encodes them with `BertEncoder`, and writes `job_embeddings.npy`, `job_ids.npy`, and `faiss.index` into `/app/data/embeddings`.

*(If you ever need to rebuild `faiss.index` from an existing `job_embeddings.npy`, run `python -m recommendation.search.build_faiss_index`.)*

If the `api` container was already hit before embeddings existed, restart it to clear the cached `_search` dependency if needed:
```powershell
docker compose restart api
```

---

### Step 4: Start the React Web Frontend

Open a new terminal in `web/`:

```powershell
cd web
npm install
npm run dev
```

Open **`http://localhost:5173`** in your browser.

From the UI you can:
- **Fast-Track Guest Upload:** Drop a `.pdf`, `.docx`, or `.txt` resume on the login screen (`POST /api/v1/resume/parse`) to immediately enter the dashboard and see matched jobs.
- **Sign Up / Login:** Create an account (`POST /api/v1/auth/signup`, `POST /api/v1/auth/login`), edit your profile (`PUT /api/v1/profile/`), save jobs, and apply to jobs.
- **Job Search ("Market"):** Search jobs by title (`POST /api/v1/jobs/search`) and filter by category, location, or score.

> **Docker API note:** `requirements-api.txt` does not include `google-generativeai`, so inside the Docker `api` container `/api/v1/resume/parse` uses local regex skill extraction (`data/skills_patterns.jsonl`). If you want Gemini-powered resume parsing (`GEMINI_API_KEY`), run the FastAPI backend locally using `requirements.txt` (see Section 5).

---

## 5. Alternative: Running Backend & Scrapers Locally (Without Docker for Python)

If you prefer running FastAPI, ETL, and Scrapy directly on your machine (keeping only PostgreSQL in Docker, or using a local PostgreSQL 16 instance):

### Step 1: Start PostgreSQL

```powershell
docker compose up -d postgres
```
*(Or use a local PostgreSQL 16 server and run `database/migrations/init_db.sql` against the `stage_radar` database.)*

### Step 2: Create a Python 3.11+ Virtual Environment & Install Dependencies

- **PowerShell (Windows):**
  ```powershell
  python -m venv .venv
  .\.venv\Scripts\Activate.ps1
  pip install -r requirements.txt
  python -m spacy download fr_core_news_md
  ```
- **Bash (Linux/macOS):**
  ```bash
  python3 -m venv .venv
  source .venv/bin/activate
  pip install -r requirements.txt
  python -m spacy download fr_core_news_md
  ```

> **Note:** On Windows, `apache-airflow==3.1.8` in `requirements.txt` may not install cleanly outside Linux/WSL. If you don't need local Airflow, install `requirements-api.txt` + `requirements-worker.txt` + `google-generativeai` + `pytest` + `httpx` instead.

### Step 3: Load Data & Build Embeddings Locally

```powershell
# Option A: Load pre-scraped JSON files from scraping/data/raw
python -m database.etl.etl_pipeline --data-dir scraping/data/raw

# Option B: Or run a spider directly (writes to PostgreSQL & data/raw/)
scrapy crawl france_travail

# Build BERT embeddings + FAISS index into local data/embeddings/
python -m recommendation.embeddings.embedding_generator
```

### Step 4: Start the FastAPI Server

```powershell
uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload
```

Verify at `http://localhost:8000/health` and `http://localhost:8000/docs`.

### Step 5: Start the Frontend

```powershell
cd web
npm install
npm run dev
```

Open `http://localhost:5173`.

---

## 6. Optional: Running Apache Airflow & Nginx

### Apache Airflow (Scheduled Scraping & ETL)

Start the Airflow stack (`airflow-init`, `airflow-webserver`, `airflow-scheduler`):

```powershell
docker compose --profile airflow up -d
```

- Web UI: **`http://localhost:8080`**
- Default credentials (from `.env.example`): **`admin` / `admin`** (configured via `AIRFLOW_ADMIN_USER` / `AIRFLOW_ADMIN_PASSWORD`)
- DAGs in `airflow/dags/`:
  - `scraping_dag`: Runs all 4 spiders daily at `06:00 UTC`.
  - `etl_dag`: Waits for `scraping_dag`, runs `database.etl.etl_pipeline`, and calls `EmbeddingGenerator().generate_and_save()` daily at `08:00 UTC`.
  - *(Note: `docker/Dockerfile.airflow` omits `torch`/`sentence-transformers`/`faiss` to keep the image light, so `etl_dag` logs a warning and skips rebuilding FAISS inside Airflow; rebuild FAISS via `docker compose exec api python -m recommendation.embeddings.embedding_generator` when needed.)*

### Nginx Reverse Proxy (Production Profile)

```powershell
docker compose --profile production up -d
```

Routes `http://localhost:80/` to FastAPI and `http://localhost:80/airflow/` to Airflow.

---

## 7. Optional: Power BI Dashboard

1. Ensure PostgreSQL is running and populated (`localhost:5432`, database `stage_radar`).
2. Open `dashboard/JobIntelligent.pbix` in **Power BI Desktop**.
3. Refresh the data source connection to `localhost:5432` / `stage_radar` using your `.env` `DB_USER` and `DB_PASSWORD`.
4. Reference SQL queries and DAX measures are also documented in `dashboard/queries/powerbi_queries.sql`.

---

## 8. Running Tests

Run unit tests (no database required):

```powershell
pytest tests/unit -v
```

Run integration tests (requires PostgreSQL running at `postgresql://job_user:changeme@localhost:5432/stage_radar`, e.g., `docker compose up -d postgres`):

```powershell
pytest tests/integration -v
```

Run the full test suite:

```powershell
pytest tests/ -v
```

---

## 9. Stopping Services

```powershell
# Stop containers (preserves database and embedding volumes)
docker compose --profile airflow --profile production down

# Stop containers AND delete volumes (wipes database and embeddings)
docker compose --profile airflow --profile production down -v
```
