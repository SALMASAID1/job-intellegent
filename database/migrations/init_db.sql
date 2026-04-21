-- =================================================================
-- init_db.sql — Database initialization for Job Intelligent
-- =================================================================
-- This script is idempotent (safe to run multiple times).
-- Mounted into PostgreSQL container at:
--   /docker-entrypoint-initdb.d/01-init.sql
-- =================================================================

-- ─────────────────────────────────────────────
-- Companies
-- ─────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS companies (
    id SERIAL PRIMARY KEY,
    name VARCHAR(200) NOT NULL UNIQUE,
    created_at TIMESTAMPTZ DEFAULT now() NOT NULL,
    updated_at TIMESTAMPTZ
);

-- ─────────────────────────────────────────────
-- Job Offers
-- ─────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS job_offers (
    id SERIAL PRIMARY KEY,
    job_id VARCHAR(64) NOT NULL UNIQUE,  -- SHA256 of URL for deduplication
    title VARCHAR(200) NOT NULL,
    company_id INT REFERENCES companies(id) ON DELETE SET NULL,
    location VARCHAR(100),
    description TEXT,
    salary VARCHAR(200),
    salary_min FLOAT,
    salary_max FLOAT,
    contract_type VARCHAR(50),
    posted_date VARCHAR(50),
    source VARCHAR(50) NOT NULL,
    url VARCHAR(500),
    skills TEXT[],                        -- PostgreSQL array for skill storage
    created_at TIMESTAMPTZ DEFAULT now() NOT NULL,
    updated_at TIMESTAMPTZ
);

-- ─────────────────────────────────────────────
-- Skills (normalised reference table)
-- ─────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS skills (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,
    category VARCHAR(50),                -- DATA_SKILL, TOOL, ML_SKILL
    created_at TIMESTAMPTZ DEFAULT now() NOT NULL,
    updated_at TIMESTAMPTZ
);

-- ─────────────────────────────────────────────
-- Users (optional authentication)
-- ─────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(320) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMPTZ DEFAULT now() NOT NULL,
    updated_at TIMESTAMPTZ
);

-- ─────────────────────────────────────────────
-- Performance Indexes
-- ─────────────────────────────────────────────

-- B-TREE indexes for common query patterns
CREATE INDEX IF NOT EXISTS idx_jobs_job_id ON job_offers USING btree (job_id);
CREATE INDEX IF NOT EXISTS idx_jobs_title ON job_offers USING btree (title);
CREATE INDEX IF NOT EXISTS idx_jobs_location ON job_offers USING btree (location);
CREATE INDEX IF NOT EXISTS idx_jobs_source ON job_offers USING btree (source);
CREATE INDEX IF NOT EXISTS idx_jobs_created ON job_offers USING btree (created_at DESC);
CREATE INDEX IF NOT EXISTS idx_jobs_company_id ON job_offers USING btree (company_id);

-- GIN index for fast ANY() queries on skills array
-- Critical for the recommendation engine and Power BI dashboard
CREATE INDEX IF NOT EXISTS idx_jobs_skills ON job_offers USING gin (skills);

-- Skills reference indexes
CREATE INDEX IF NOT EXISTS idx_skills_category ON skills USING btree (category);
CREATE INDEX IF NOT EXISTS idx_skills_name ON skills USING btree (name);

-- Users indexes
CREATE INDEX IF NOT EXISTS idx_users_email ON users USING btree (email);

-- ─────────────────────────────────────────────
-- Confirmation
-- ─────────────────────────────────────────────
DO $$
BEGIN
    RAISE NOTICE '    Job Intelligent database initialized successfully';
    RAISE NOTICE '   Tables: companies, job_offers, skills, users';
    RAISE NOTICE '   Indexes: GIN on skills[], B-TREE on key columns';
END $$;
