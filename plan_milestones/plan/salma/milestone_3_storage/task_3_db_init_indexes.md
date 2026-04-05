# Milestone 3 · Task 3 — DB Init SQL & Indexes

**Owner:** Salma  
**Phase:** Phase 3 — Storage & Database  
**Branch:** `salma`  
**Week(s):** W10

---

## 🎯 Objective

Write the init SQL script and add indexes for optimised query performance.

---

## ✅ Prerequisites

- PostgreSQL 16 running
- Models from Task 1 defined

---

## 🛠️ Step-by-Step Implementation

### 1. `database/migrations/init_db.sql`
```sql
-- Companies
CREATE TABLE IF NOT EXISTS companies (
    id SERIAL PRIMARY KEY,
    name VARCHAR(200) NOT NULL UNIQUE,
    created_at TIMESTAMPTZ DEFAULT now()
);

-- Job Offers
CREATE TABLE IF NOT EXISTS job_offers (
    id SERIAL PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    company_id INT REFERENCES companies(id) ON DELETE SET NULL,
    location VARCHAR(100),
    description TEXT,
    salary_min FLOAT,
    salary_max FLOAT,
    source VARCHAR(50) NOT NULL,
    url VARCHAR(500),
    skills TEXT[],
    created_at TIMESTAMPTZ DEFAULT now(),
    updated_at TIMESTAMPTZ
);

-- Skills (normalised)
CREATE TABLE IF NOT EXISTS skills (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,
    category VARCHAR(50)
);

-- Performance indexes
CREATE INDEX IF NOT EXISTS idx_jobs_title ON job_offers USING btree (title);
CREATE INDEX IF NOT EXISTS idx_jobs_location ON job_offers USING btree (location);
CREATE INDEX IF NOT EXISTS idx_jobs_source ON job_offers USING btree (source);
CREATE INDEX IF NOT EXISTS idx_jobs_skills ON job_offers USING gin (skills);
CREATE INDEX IF NOT EXISTS idx_jobs_created ON job_offers USING btree (created_at DESC);
```

### 2. Apply to database
```bash
psql $DATABASE_URL -f database/migrations/init_db.sql
# Verify:
psql $DATABASE_URL -c "\dt"
psql $DATABASE_URL -c "\di"
```

---

## 🔀 Git Commands

```bash
# Start work
git checkout salma
git pull origin salma
git pull origin main

git add database/migrations/init_db.sql
git commit -m "feat(db): init SQL with GIN index on skills array and B-TREE indexes"


# Push & open PR if milestone complete
git push origin salma
```

---

## ✔️ Done Criteria

- [ ] All 3 tables created successfully
- [ ] GIN index on `skills` array column
- [ ] B-TREE indexes on title, location, source, created_at
- [ ] Script is idempotent (`IF NOT EXISTS`)

---

## 📝 Notes

GIN index on the skills TEXT[] column is critical for fast `ANY()` queries used by the recommendation engine.
