# FastAPI Backend (`api/`)

The Backend API acts as the core traffic controller and logic orchestrator for the Job-Intelligent platform. It is built using **FastAPI** to naturally support massive async I/O routines against the database and AI inferences.

## Core Responsibilities
- Serve HTTP endpoints natively communicating via standardized JSON to the Frontend.
- Handle OAuth2 JWT Security token encoding, managing Identity states securely.
- Execute direct interactions against the `database/repositories` modules to persist intelligence securely.
- Pipe resume files safely via `python-multipart` into memory, transforming PDFs into parsed plaintext logic.

---

## Directory Structure & Component Mapping

### 1. `main.py`
The primary operational entrypoint.
- Injects standard CORS middleware allowing `localhost:5173` (React) to tunnel into `localhost:8000` (FastAPI).
- Loads standard environment files automatically utilizing `python-dotenv`.
- Instantiates router bindings seamlessly assigning prefixes like `/api/v1/jobs`.

### 2. `/routers`
Logical module endpoints defining specific feature scopes.
- `auth.py`: Direct interactions handling Registration and Session JWT creation.
- `resume.py`: The single endpoint proxy handling CV `.pdf` drops. Immediately routes data to `services.resume_parsing`.
- `recommendations.py`: Submits user skill profiles directly against `FAISS` algorithms to return `JobRecommendation` sorted sequences.

### 3. `/services`
Heavy lifting operational modules abstracted from Routing logic.
- `resume_parsing.py`: A highly specialized parser running raw text extraction natively through `pypdf`, backed by advanced heuristic processing via an active **Gemini 1.5 Flash AI** integration. Automatically drops to backup standard RegEx processors if API access terminates safely.

### 4. `/schemas`
Pydantic data validation objects ensuring contract strictness.
- `models.py` / `auth.py`: Defines `RecommendationResponse`, `ProfileRequest`, and JWT Tokens guaranteeing what React delivers mathematically matches database constraints natively.

### 5. `security.py` & `dependencies.py`
Shared architectural assets.
- Resolves HTTP Bearer logic into active integer user ID validation protocols.
- Bootstraps active FAISS matrices safely at server boot avoiding memory overload.
