# System Architecture Overview

The Job-Intelligent platform is a comprehensive AI-powered career engine and job recommendation system. It bridges the gap between job scraping pipelines, AI-driven resume metadata extraction, semantic similarity matching, and a modern, state-of-the-art frontend.

---

## High-Level Workflow

```mermaid
graph TD
    User([User Phase]) -- 1. Upload Resume --> FE[Web Frontend]
    FE -- 2. Parse Profile --> BE[FastAPI Backend]
    
    subgraph Data Ingestion
        SC[Scrapy Crawlers] -- A. Fetch Jobs --> DB[(PostgreSQL Database)]
        AF[Airflow DAGs] -- B. Process & Vectorize --> FI[FAISS Embeddings Index]
    end
    
    subgraph Core System
        BE -- 3. Query Semantic Search --> FI
        FI -- 4. Return Closest Match IDs --> BE
        BE -- 5. Fetch Metadata --> DB
        BE -- 6. Apply Custom Score Engine --> BE
    end
    
    BE -- 7. Provide Job Recommendations --> FE
```

## The 6 Pillars of the Platform

### 1. The Frontend (`web/`)
A responsive, ultra-modern Single Page Application built with **React** and **Vite**. It handles the interactive UI, user auth lifecycle, and CV upload drag-down logic. See [web_frontend.md](web_frontend.md) for details.

### 2. The Backend (`api/`)
A high-performance **FastAPI** server that ties everything together. It handles resume parsing via Gemini Flash, routes recommendation requests to FAISS, and persists interactions to PostgreSQL. See [api_backend.md](api_backend.md) for details.

### 3. The Database (`database/`)
A synchronized ORM pattern using **SQLAlchemy** mapping tables (Jobs, Users, Resumes, etc.) to **PostgreSQL**. See [database_layer.md](database_layer.md) for details.

### 4. Semantic Search engine (`recommendation/`)
A scalable **HuggingFace** BERT local embedding generator matched with a **Meta FAISS** flat vector similarity index space. See [ai_recommendations.md](ai_recommendations.md) for details.

### 5. Automated Data Retrieval (`scraping/` & `airflow/`)
Robust web spiders built with **Scrapy** and orchestrated via **Apache Airflow** to keep the job index fresh. See [scraping_and_orchestration.md](scraping_and_orchestration.md) for details.

### 6. Infrastructure (`docker-compose.yml`)
Complete local environment decoupling the various processes into isolated operational nodes. See [infrastructure.md](infrastructure.md) for details.
