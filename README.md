# Job Intelligence Platform

## Overview
- Comprehensive job market intelligence platform that scrapes, processes, and analyzes job postings.
- Provides intelligent job matching, recommendations, and market insights.

## CV Upload (React + FastAPI)

### Run API + Postgres (Docker)
- `docker compose up -d postgres api`
- API: `http://localhost:8000/docs`

Note: if you already have a `postgres_data` volume, changes to `database/migrations/init_db.sql` won't apply until you reset the volume.

### Run React UI
- `cd web`
- `npm install`
- `npm run dev`

By default the UI calls `http://localhost:8000`. Override with:
- `VITE_API_BASE_URL` (e.g. `http://localhost:8000`)

## API Endpoints
- `POST /api/v1/resume/parse` (multipart: `file`) → returns `ProfileRequest`
- `POST /api/v1/recommend` (json: `ProfileRequest`) → returns `RecommendationResponse`
- `POST /api/v1/auth/signup` (json: email/password) → returns token
- `POST /api/v1/auth/login` (json: email/password) → returns token

