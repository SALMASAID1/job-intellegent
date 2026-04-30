# Job-Intelligent API Documentation

> Version: 1.0.0 (Academic Release)  
> Base URL: `http://localhost:8000/api/v1`

## 1. Authentication

The platform uses JWT (JSON Web Tokens) for authenticating users. Guest flows (resume upload/recommend) do NOT require authentication.

### Signup
`POST /auth/signup`

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "securepassword123"
}
```

**Response (200):**
```json
{
  "user_id": 1,
  "access_token": "eyJhbG...",
  "token_type": "bearer"
}
```

### Login
`POST /auth/login`

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "securepassword123"
}
```

---

## 2. Resume & Profiles

### Parse Resume (Guest/Auth)
`POST /resume/parse`

Extracts skills, location, and role preferences from an uploaded file (PDF, DOCX, TXT).

**Request (Multipart Form Data):**
- `file`: The resume file.

**Response (200):**
```json
{
  "skills": ["python", "sql", "docker"],
  "location": "Paris",
  "title_preference": "Data Engineer"
}
```

---

## 3. Job Recommendations

### Get Recommendations
`POST /recommend`

Returns a list of matching jobs from the database based on a profile.

**Request Body:**
```json
{
  "skills": ["python", "sql"],
  "location": "Paris",
  "title_preference": "Data Engineer"
}
```

**Response (200):**
```json
{
  "query": { ... },
  "total": 3,
  "jobs": [
    {
      "job_id": 101,
      "title": "Data Engineer",
      "company": "ACME Corp",
      "location": "Paris",
      "score": 0.95,
      "skills": ["python", "sql", "spark"],
      "description": "...",
      "url": "...",
      "salary": "45k-55k"
    }
  ]
}
```

---

## 4. Error Codes

| Status | Meaning | Description |
| :--- | :--- | :--- |
| **401** | Unauthorized | Invalid credentials or missing token for protected routes. |
| **422** | Unprocessable | Invalid request body or unsupported file format for resume. |
| **503** | Service Unavailable | The FAISS recommendation index is not yet built. |
