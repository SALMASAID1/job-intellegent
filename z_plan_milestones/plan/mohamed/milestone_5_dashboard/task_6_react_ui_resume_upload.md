# Milestone 5 · Task 6 — React Web UI (Upload Resume → Recommendations)

**Owner:** Mohamed  
**Phase:** Phase 5 — User Interface (Web)  
**Branch:** `mohamed`  
**Week(s):** W11-W12

---

## 🎯 Objective

Deliver a simple web interface (React) where a user:

1) can optionally sign up / login
2) or continue as a guest (no authentication)
3) uploads a CV/Resume
4) sees extracted skills (and optionally location/title)
5) requests job recommendations from the existing database

---

## ✅ Prerequisites

- Task 5 complete: `POST /api/v1/resume/parse`
- Milestone 4 endpoint available: `POST /api/v1/recommend`
- Decide API base URL for dev (example: `http://localhost:8000`)

Optional (accounts):
- Auth endpoints available (see Task 7)

---

## 🛠️ Step-by-Step Implementation

### 1. Scaffold a React app
Use Vite for a minimal setup:

```bash
npm create vite@latest web -- --template react
cd web
npm install
npm run dev
```

### 2. UI (MVP)
Single page with:

- Optional auth section:
  - "Continue as guest" (default)
  - or "Login" / "Sign up" (if implemented)
- File input (`.pdf`, `.docx`, `.txt`)
- “Parse resume” button
- Editable form fields populated from parse result:
  - skills (tags or comma-separated)
  - location (text)
  - title_preference (text)
- “Get recommendations” button
- Results table: title, company, location, score

### 3. API calls

- Parse:
  - `POST /api/v1/resume/parse` (multipart/form-data)
- Recommend:
  - `POST /api/v1/recommend` with the parsed/edited profile

Optional (accounts):

- Sign up: `POST /api/v1/auth/signup`
- Login: `POST /api/v1/auth/login`
- If authenticated, send `Authorization: Bearer <token>` where required (depending on your backend design)

### 4. Error handling

- Show a clear message if API returns 503 (index not built yet)
- Show a clear message if resume parsing fails (422)

---

## ✔️ Done Criteria

- [ ] User can upload a resume and get extracted skills
- [ ] User can proceed as guest (no login required)
- [ ] User can sign up / login (if auth implemented)
- [ ] User can edit extracted fields before requesting recommendations
- [ ] Recommendations render sorted by score
- [ ] Works end-to-end with the local Docker stack (DB + API) or local dev server

---

## 📝 Notes

- Keep this MVP intentionally small: one page and the two API calls.
- Styling can be minimal; the key deliverable is the user flow + correctness.
