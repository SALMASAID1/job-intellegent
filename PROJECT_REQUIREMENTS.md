# Job Intelligent — Project Requirements

This document outlines all the requirements needed to develop, run, and deploy the Job Intelligent platform.

## 1. System Requirements

| Requirement | Version | Description |
| :--- | :--- | :--- |
| **Operating System** | Windows / Linux / macOS | Tested primarily on Windows & Linux (Docker). |
| **Docker** | 24.0+ | Required for multi-service orchestration. |
| **Docker Compose** | 2.20+ | Required for service management. |
| **Python** | 3.12+ | Core language for Backend, Scraper, and AI. |
| **Node.js** | 20.x+ | Required for the React Web Frontend. |
| **PostgreSQL** | 16.x | Primary relational database. |

## 2. Python Dependencies

See [requirements.txt](requirements.txt) for the complete list. Key packages include:
- **FastAPI**: Backend API.
- **Scrapy**: Web scraping.
- **Sentence-Transformers**: AI embeddings.
- **FAISS**: Vector similarity search.
- **spaCy**: NLP processing (`fr_core_news_md`).
- **Apache Airflow**: Workflow orchestration.
- **Google Generative AI**: Gemini 1.5 Flash integration.

## 3. Frontend Requirements (Node.js)

Located in the `web/` directory. Initialize with:
```bash
cd web
npm install
```

- **Vite + React 18**: Frontend framework.
- **Tailwind CSS 4.0**: Styling.
- **Motion**: Fluid UI animations.
- **Recharts**: Data visualization.
- **@google/genai**: Browser-side AI features.

## 4. Hardware Recommendations

Due to the use of transformer models and a FAISS index:

- **Minimum RAM**: 8 GB.
- **Recommended RAM**: 16 GB.
- **Storage**: ~2.5 GB for Docker images and model weights.

## 5. Needed API Keys (`.env`)

Copy `.env.example` to `.env` and provide these keys:

1. `FT_CLIENT_ID` / `FT_CLIENT_SECRET`: France Travail API.
2. `GEMINI_API_KEY`: Google AI Studio key for resume parsing.
3. `AIRFLOW__CORE__FERNET_KEY`: Required for Airflow encryption.

---
*Created by Antigravity AI.*
