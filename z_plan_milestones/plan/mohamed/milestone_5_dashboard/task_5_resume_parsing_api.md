# Milestone 5 · Task 5 — Resume/CV Parsing API (FastAPI)

**Owner:** Mohamed  
**Phase:** Phase 5 — User Interface (Web)  
**Branch:** `mohamed`  
**Week(s):** W10-W11

---

## 🎯 Objective

Allow a user to upload a CV/Resume (PDF/DOCX/TXT), extract relevant information (minimum: skills), and return a structured `ProfileRequest`-compatible payload that can be sent to the recommendation endpoint.

Authentication requirement (product):

- The user can **sign up / login** (optional), but must also be able to **upload a CV as a guest** (no login).
- Therefore, resume parsing must work in both modes.

This enables the final user journey:

1) Upload resume → 2) Parse → 3) Recommend jobs from DB.

---

## ✅ Prerequisites

- Milestone 4 complete and `POST /api/v1/recommend` working
- FastAPI service running
- Agree on supported file types for MVP: **PDF + DOCX + TXT**

Recommended lightweight deps:
- `pypdf` (PDF text extraction)
- `python-docx` (DOCX text extraction)

Optional (if implementing accounts):
- Auth endpoints available (see Task 7)

---

## 🛠️ Step-by-Step Implementation

### 1. Add a resume parsing router
Create a new router file, e.g. `api/routers/resume.py` (or implement in `api/routers/profiles.py`).

Endpoint options (choose one for MVP):

- **Option A (two-step)**
  - `POST /api/v1/resume/parse` → returns extracted profile fields
  - Frontend then calls `POST /api/v1/recommend`

- **Option B (one-step)**
  - `POST /api/v1/recommend/from-resume` → returns recommendations directly

MVP recommendation: **Option A** (clean separation, easier testing).

Auth behavior:

- Endpoint must be callable **without** authentication (guest flow).
- If a user is authenticated, you may optionally attach `user_id` internally for saving history (optional for MVP).

### 2. Accept file uploads safely
Use `UploadFile` and enforce:
- Maximum file size (e.g. 5–10 MB)
- Allowed extensions and content-type checks
- Reject empty files

### 3. Extract text from the resume
Implement `extract_text(file_bytes, filename)` with format detection:
- `.pdf` → `pypdf.PdfReader`
- `.docx` → `python-docx`
- `.txt` → decode as UTF-8 with fallback

If extraction fails, return HTTP 422 with an explanation.

### 4. Extract skills using the existing skills patterns
Reuse the project skill patterns (`data/skills_patterns.jsonl`).

Minimal extraction requirements:
- Skills list (`List[str]`)

Nice-to-have (optional for MVP):
- `title_preference` (heuristic from top lines / frequent job title keywords)
- `location` (simple keyword match using `data/mappings/locations.json`)

### 5. Return a structured payload
Return JSON shaped like `ProfileRequest`:

```json
{
  "skills": ["python", "sql", "docker"],
  "location": "Paris",
  "title_preference": "Data Engineer"
}
```

### 6. Manual test

```bash
curl -X POST "http://localhost:8000/api/v1/resume/parse" \
  -F "file=@./tests/fixtures/resume_sample.pdf"
```

---

## ✔️ Done Criteria

- [ ] `POST /api/v1/resume/parse` accepts PDF/DOCX/TXT
- [ ] Returns extracted `skills` with non-empty output for a realistic resume
- [ ] Clear error messages for unsupported formats / parse failures
- [ ] No secrets/logging of full resume text in production logs
- [ ] Endpoint works both as guest (no auth) and authenticated (if auth exists)

---

## 📝 Notes

- For the academic demo, it’s acceptable if scanned PDFs fail (no OCR). Mention this limitation.
- Keep extraction deterministic (no LLM required). You can enhance later with embeddings/LLMs if needed.
