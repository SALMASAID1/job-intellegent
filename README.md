# Job-Intelligent 🚀

> **AI-Powered Career Intelligence & Job Matching Engine**

Job-Intelligent is a high-performance platform designed to analyze the job market, extract actionable insights, and provide ultra-personalized job recommendations. It uses BERT embeddings and vector similarity search (FAISS) to match profiles against a massive database of processed job offers.

---

## ✨ Key Features

- **Fast-Track Guest Flow**: Upload your CV (PDF/DOCX/TXT) and get instant job recommendations without creating an account.
- **Deep Semantic Matching**: Uses BERT Transformers to understand the context of your skills, not just keyword matching.
- **AI-Enhanced Parsing**: Integrated with **Google Gemini 1.5 Flash** for structural analysis of resumes.
- **Market Intelligence**: Comprehensive Power BI dashboard for salary benchmarking and skill demand analysis.
- **Unified Pipeline**: Scrapy-based ingestion from multiple sources (LinkedIn, Indeed, France-Travail) orchestrated via Apache Airflow.

---

## 🏗️ Architecture

```mermaid
graph TD
    A[Data Sources] --> B[Scrapy Spiders]
    B --> C[Processing Pipeline]
    C --> D[(PostgreSQL)]
    D --> E[Recommendation Engine]
    E --> F[FastAPI Backend]
    F --> G[React Web UI]
    D --> H[Power BI Dashboard]
    
    subgraph "AI Layer"
    I[BERT Encoder] --> E
    J[FAISS Index] --> E
    K[Gemini 1.5 Flash] --> F
    end
```

---

## 🚀 Quick Start

### 1. Prerequisites
- Docker & Docker Compose
- Node.js 20+
- Python 3.11+
- [Google AI Studio Key](https://aistudio.google.com/) (Optional, for Gemini parsing)

### 2. Environment Setup
Copy the example environment file and fill in your keys:
```bash
cp .env.example .env
```

### 3. Launch with Docker
```bash
docker compose up -d
```
The following services will start:
- **API**: `http://localhost:8000/docs`
- **Postgres**: `localhost:5432`
- **Airflow**: `http://localhost:8080` (Default: airflow/airflow)

### 4. Run the Web UI
```bash
cd web
npm install
npm run dev
```
Navigate to `http://localhost:5173`.

---

## 🛠️ Technology Stack

| Component | Technology |
| :--- | :--- |
| **Backend** | Python 3.11, FastAPI, SQLAlchemy |
| **Frontend** | React 18, Vite, Tailwind CSS 4.0, Motion |
| **Database** | PostgreSQL 16 |
| **AI/ML** | BERT (Sentence-Transformers), FAISS, Gemini AI |
| **Scraping** | Scrapy |
| **Orchestration** | Apache Airflow |
| **Analytics** | Power BI |

---

## 🧪 Testing

Run the full test suite (Unit + Integration):
```bash
pytest tests/ -v
```

---

## 📄 Documentation

- [API Documentation](docs/api_documentation.md)
- [Architecture Details](docs/architecture.md)
- [Database Schema](docs/database_layer.md)

---
*Developed for Academic Final Project - 2026.*
