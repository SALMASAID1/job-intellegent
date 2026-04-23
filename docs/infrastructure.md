# Infrastructure & Deployment

The Job-Intelligent project is constructed to be fundamentally containerizable and natively independent per-service block utilizing standard Docker methodology.

## System Dependencies
- Docker
- Node.js (for direct isolated frontend UI tests)
- Python 3.10+ (for API routing logic operations)

## Environment Properties (`.env`)
The platform reads environment rules rigorously to dictate communication ports native strictly to its internal dependencies avoiding external overlaps.
- `GEMINI_API_KEY`: Google AI studio connection token handling the CV logic fallback natively.
- `POSTGRES_USER` / `POSTGRES_PASSWORD`: The strict default Database credentials logic mapped for ORM sessions.
- `AUTH_SECRET_KEY`: JWT mathematical salt dictating active frontend Session validation integrity mathematically.

## Docker Segments (`docker-compose.yml`)
The composition layer boots several isolated network spaces specifically tied together via logic bridging dynamically assigned inside `docker-compose`.

1. **DB Segment (`postgres:15`)**: Initializes the physical database array securely mapping a logical host volume `postgres_data` allowing persistency surviving active restart cycles natively.
2. **Web Segment**: Uses pure standard multi-stage builds running the Vite JS process mapping active port `5173` towards `localhost`.
3. **API Segment**: Executes `uvicorn` inside Python containers natively targeting standard Fast Api `8000` parameters.

Currently, running `docker-compose up --build` generates the entire environment autonomously handling cross-service initialization requirements automatically natively avoiding arbitrary start-up sequences logically.
