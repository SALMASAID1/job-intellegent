# Milestone 5 · Task 7 — Authentication (Optional): Sign Up / Login

**Owner:** Mohamed  
**Phase:** Phase 5 — User Interface (Web)  
**Branch:** `mohamed`  
**Week(s):** W11-W12

---

## 🎯 Objective

Provide optional user accounts:

- Users can **sign up** and **login**
- Users can still use the product as a **guest** (resume upload + recommendations without auth)

Auth is used mainly for convenience features (optional): saving a profile, history of uploads, saved searches.

---

## ✅ Prerequisites

- Database available (PostgreSQL)
- FastAPI service in place

Recommended dependencies (choose one approach):

- Password hashing: `passlib[bcrypt]`
- JWT: `python-jose[cryptography]` (or `PyJWT`)

---

## 🛠️ Step-by-Step Implementation

### 1. Add DB model(s)
Minimum:

- `users` table with:
  - `id` (PK)
  - `email` (unique)
  - `password_hash`
  - timestamps

Optional:

- `user_profiles` or `saved_profiles` table
- `resume_uploads` table (stores metadata only; avoid storing raw resumes unless required)

### 2. Add auth router
Create `api/routers/auth.py`:

- `POST /api/v1/auth/signup`
  - Input: email + password
  - Output: user id (and optionally token)

- `POST /api/v1/auth/login`
  - Input: email + password
  - Output: access token (JWT)

### 3. Define the security model

- Use hashed passwords only (never store plaintext)
- Use short-lived JWT access tokens
- Keep **resume parsing endpoint usable without auth** (guest flow)

If you want to restrict anything, restrict only the convenience features (history, saved profiles), not the core “guest upload → recommend” path.

### 4. Frontend wiring
In React UI:

- Default state: guest mode
- Provide Sign up / Login forms
- Store token in memory (MVP) or secure storage (later)

---

## ✔️ Done Criteria

- [ ] `POST /api/v1/auth/signup` creates a user
- [ ] `POST /api/v1/auth/login` returns a token for valid credentials
- [ ] Guest flow still works end-to-end (no auth required)
- [ ] Passwords are hashed (bcrypt/argon2)

---

## 📝 Notes

- For an academic submission, it’s fine if the account system is minimal.
- Avoid storing the full raw resume file unless you have a strong reason (privacy).
