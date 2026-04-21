# Milestone 6 · Task 3 — Docker & Docker Compose

**Owner:** Mohamed  
**Phase:** Phase 6 — Testing & Deployment  
**Branch:** `mohamed`  
**Week(s):** W12-W13

---

## 🎯 Objective

Containerise the API and scraper services with multi-stage Dockerfiles and orchestrate everything via docker-compose.

---

## ✅ Prerequisites

- Docker 24.0+ installed
- All services working locally

---

## 🛠️ Step-by-Step Implementation

### 1. `docker/Dockerfile.api`
```dockerfile
# Stage 1: Build
FROM python:3.11-slim AS builder
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Stage 2: Runtime
FROM python:3.11-slim AS runtime
WORKDIR /app
COPY --from=builder /usr/local/lib/python3.11/site-packages/ /usr/local/lib/python3.11/site-packages/
COPY . .
EXPOSE 8000
CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### 2. `docker/Dockerfile.scraper`
```dockerfile
FROM python:3.11-slim
RUN apt-get update && apt-get install -y chromium chromium-driver && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
CMD ["python", "-m", "database.etl.etl_pipeline"]
```

### 3. `docker-compose.yml` (key services)
```yaml
services:
  postgres:
    image: postgres:16-alpine
    environment:
      POSTGRES_DB: job_intelligent
      POSTGRES_USER: ${DB_USER}
      POSTGRES_PASSWORD: ${DB_PASSWORD}
    volumes:
      - postgres_data:/var/lib/postgresql/data
      - ./database/migrations/init_db.sql:/docker-entrypoint-initdb.d/init.sql
    ports:
      - "5432:5432"

  api:
    build:
      context: .
      dockerfile: docker/Dockerfile.api
    env_file: .env
    ports:
      - "8000:8000"
    depends_on:
      - postgres

  # Optional: Web UI (React)
  # frontend:
  #   build:
  #     context: ./web
  #     dockerfile: Dockerfile
  #   environment:
  #     - VITE_API_BASE_URL=http://api:8000
  #   ports:
  #     - "5173:5173"
  #   depends_on:
  #     - api

  scraper:
    build:
      context: .
      dockerfile: docker/Dockerfile.scraper
    env_file: .env
    depends_on:
      - postgres

volumes:
  postgres_data:
```

### 4. Build and run
```bash
docker compose build
docker compose up -d
docker compose ps     # all services healthy?
curl http://localhost:8000/docs
```

---

## 🔀 Git Commands

```bash
# Start work
git checkout mohamed
git pull origin mohamed
git pull origin main

git add docker/ docker-compose.yml
git commit -m "feat(docker): multi-stage Dockerfiles for API and scraper + compose config"


# Push & open PR if milestone complete
git push origin mohamed
```

---

## ✔️ Done Criteria

- [ ] `docker compose up -d` starts all services
- [ ] API reachable at http://localhost:8000
- [ ] (If Web UI added) frontend reachable and can call API
- [ ] PostgreSQL persists data via named volume
- [ ] `docker compose ps` shows all services healthy

---

## 📝 Notes

Use `.env` for secrets — never hardcode credentials in Dockerfiles or docker-compose.yml.
