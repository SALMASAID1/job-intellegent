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
-- User Profiles
-- Stores the high-level career identity shown on the
-- dashboard ProfileCard and the full ProfilePage.
-- ─────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS user_profiles (
    id SERIAL PRIMARY KEY,
    user_id INT UNIQUE REFERENCES users(id) ON DELETE CASCADE,
    full_name VARCHAR(200),
    headline VARCHAR(200),
    location VARCHAR(100),
    bio TEXT,
    resume_name VARCHAR(255),
    resume_text TEXT,
    skills TEXT[] DEFAULT '{}',
    completeness_score INTEGER NOT NULL DEFAULT 0 CHECK (completeness_score BETWEEN 0 AND 100),
    created_at TIMESTAMPTZ DEFAULT now() NOT NULL,
    updated_at TIMESTAMPTZ
);

-- ─────────────────────────────────────────────
-- User Timeline (Professional Trajectory)
-- Each row is one career entry displayed on the ProfilePage
-- timeline under "Professional Trajectory".
-- ─────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS user_timeline (
    id SERIAL PRIMARY KEY,
    profile_id INT NOT NULL REFERENCES user_profiles(id) ON DELETE CASCADE,
    title VARCHAR(200) NOT NULL,
    company VARCHAR(200) NOT NULL,
    period VARCHAR(50),
    description TEXT,
    sort_order INTEGER NOT NULL DEFAULT 0,
    created_at TIMESTAMPTZ DEFAULT now() NOT NULL,
    updated_at TIMESTAMPTZ
);

-- ─────────────────────────────────────────────
-- User Education
-- Each row is one education entry (degree, school, year)
-- displayed on the ProfilePage.
-- ─────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS user_education (
    id SERIAL PRIMARY KEY,
    profile_id INT NOT NULL REFERENCES user_profiles(id) ON DELETE CASCADE,
    degree VARCHAR(200) NOT NULL,
    school VARCHAR(200) NOT NULL,
    year VARCHAR(10),
    sort_order INTEGER NOT NULL DEFAULT 0,
    created_at TIMESTAMPTZ DEFAULT now() NOT NULL,
    updated_at TIMESTAMPTZ
);

-- ─────────────────────────────────────────────
-- User Social Links
-- LinkedIn, GitHub, Twitter, etc. displayed on
-- the ProfilePage identity card.
-- ─────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS user_social_links (
    id SERIAL PRIMARY KEY,
    profile_id INT NOT NULL REFERENCES user_profiles(id) ON DELETE CASCADE,
    platform VARCHAR(50) NOT NULL,
    url VARCHAR(500) NOT NULL,
    created_at TIMESTAMPTZ DEFAULT now() NOT NULL,
    updated_at TIMESTAMPTZ
);

-- ─────────────────────────────────────────────
-- Resume Uploads / Parsed CVs
-- Tracks resume indexing, re-parsing, and audit history.
-- ─────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS resumes (
    id SERIAL PRIMARY KEY,
    user_id INT REFERENCES users(id) ON DELETE SET NULL,
    original_filename VARCHAR(255) NOT NULL,
    mime_type VARCHAR(100),
    storage_path VARCHAR(500),
    file_hash VARCHAR(128) UNIQUE,
    extracted_text TEXT,
    extracted_skills TEXT[],
    extracted_location VARCHAR(100),
    extracted_title_preference VARCHAR(200),
    parse_status VARCHAR(30) NOT NULL DEFAULT 'processed',
    created_at TIMESTAMPTZ DEFAULT now() NOT NULL,
    updated_at TIMESTAMPTZ
);

-- ─────────────────────────────────────────────
-- Recommendation Runs
-- Captures each AI matching request so results
-- can be reloaded later.
-- ─────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS recommendation_runs (
    id SERIAL PRIMARY KEY,
    user_id INT REFERENCES users(id) ON DELETE SET NULL,
    profile_id INT REFERENCES user_profiles(id) ON DELETE SET NULL,
    resume_id INT REFERENCES resumes(id) ON DELETE SET NULL,
    query_text VARCHAR(500),
    profile_snapshot JSONB NOT NULL DEFAULT '{}'::jsonb,
    result_count INTEGER NOT NULL DEFAULT 0,
    created_at TIMESTAMPTZ DEFAULT now() NOT NULL,
    updated_at TIMESTAMPTZ
);

CREATE TABLE IF NOT EXISTS recommendation_items (
    id SERIAL PRIMARY KEY,
    recommendation_run_id INT NOT NULL REFERENCES recommendation_runs(id) ON DELETE CASCADE,
    job_offer_id INT NOT NULL REFERENCES job_offers(id) ON DELETE CASCADE,
    rank_position INTEGER NOT NULL,
    score NUMERIC(6,4) NOT NULL,
    created_at TIMESTAMPTZ DEFAULT now() NOT NULL,
    UNIQUE (recommendation_run_id, job_offer_id)
);

-- ─────────────────────────────────────────────
-- Saved Jobs (bookmarked / ❤️ favorited)
-- Maps to the heart action on JobCards and
-- the "Recently Saved" DashboardPage section.
-- ─────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS saved_jobs (
    id SERIAL PRIMARY KEY,
    user_id INT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    job_offer_id INT NOT NULL REFERENCES job_offers(id) ON DELETE CASCADE,
    notes TEXT,
    saved_at TIMESTAMPTZ DEFAULT now() NOT NULL,
    UNIQUE (user_id, job_offer_id)
);

-- ─────────────────────────────────────────────
-- Job Applications
-- Tracks the full application lifecycle:
--   draft → applied → under_review → interviewing → offer_received → rejected
-- Displayed on the "Application Tracking" DashboardPage section.
-- ─────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS job_applications (
    id SERIAL PRIMARY KEY,
    user_id INT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    job_offer_id INT NOT NULL REFERENCES job_offers(id) ON DELETE CASCADE,
    status VARCHAR(30) NOT NULL DEFAULT 'draft',
    source VARCHAR(50),
    notes TEXT,
    applied_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT now() NOT NULL,
    updated_at TIMESTAMPTZ,
    UNIQUE (user_id, job_offer_id)
);

-- ─────────────────────────────────────────────
-- Notifications
-- In-app notification system for the bell icon panel.
-- Categories: match, application, network, system
-- ─────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS notifications (
    id SERIAL PRIMARY KEY,
    user_id INT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title VARCHAR(200) NOT NULL,
    message TEXT,
    category VARCHAR(50),
    is_read BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMPTZ DEFAULT now() NOT NULL
);


-- =================================================================
-- Performance Indexes
-- =================================================================

-- B-TREE indexes for common query patterns
CREATE INDEX IF NOT EXISTS idx_jobs_job_id          ON job_offers USING btree (job_id);
CREATE INDEX IF NOT EXISTS idx_jobs_title           ON job_offers USING btree (title);
CREATE INDEX IF NOT EXISTS idx_jobs_location        ON job_offers USING btree (location);
CREATE INDEX IF NOT EXISTS idx_jobs_source          ON job_offers USING btree (source);
CREATE INDEX IF NOT EXISTS idx_jobs_created         ON job_offers USING btree (created_at DESC);
CREATE INDEX IF NOT EXISTS idx_jobs_company_id      ON job_offers USING btree (company_id);

-- GIN index for fast ANY() queries on skills array
CREATE INDEX IF NOT EXISTS idx_jobs_skills          ON job_offers USING gin (skills);

-- Skills reference indexes
CREATE INDEX IF NOT EXISTS idx_skills_category      ON skills USING btree (category);
CREATE INDEX IF NOT EXISTS idx_skills_name          ON skills USING btree (name);

-- Users indexes
CREATE INDEX IF NOT EXISTS idx_users_email          ON users USING btree (email);

-- User Profile indexes
CREATE INDEX IF NOT EXISTS idx_user_profiles_user_id   ON user_profiles USING btree (user_id);
CREATE INDEX IF NOT EXISTS idx_user_profiles_location  ON user_profiles USING btree (location);

-- User Timeline indexes
CREATE INDEX IF NOT EXISTS idx_user_timeline_profile_id ON user_timeline USING btree (profile_id);

-- User Education indexes
CREATE INDEX IF NOT EXISTS idx_user_education_profile_id ON user_education USING btree (profile_id);

-- User Social Links indexes
CREATE INDEX IF NOT EXISTS idx_user_social_links_profile_id ON user_social_links USING btree (profile_id);

-- Resume indexes
CREATE INDEX IF NOT EXISTS idx_resumes_user_id     ON resumes USING btree (user_id);
CREATE INDEX IF NOT EXISTS idx_resumes_status      ON resumes USING btree (parse_status);

-- Recommendation indexes
CREATE INDEX IF NOT EXISTS idx_recommendation_runs_user_id    ON recommendation_runs USING btree (user_id);
CREATE INDEX IF NOT EXISTS idx_recommendation_runs_created    ON recommendation_runs USING btree (created_at DESC);
CREATE INDEX IF NOT EXISTS idx_recommendation_items_run_id    ON recommendation_items USING btree (recommendation_run_id);
CREATE INDEX IF NOT EXISTS idx_recommendation_items_job_offer ON recommendation_items USING btree (job_offer_id);

-- Saved Jobs indexes
CREATE INDEX IF NOT EXISTS idx_saved_jobs_user_id       ON saved_jobs USING btree (user_id);
CREATE INDEX IF NOT EXISTS idx_saved_jobs_job_offer_id  ON saved_jobs USING btree (job_offer_id);

-- Job Applications indexes
CREATE INDEX IF NOT EXISTS idx_job_applications_user_id       ON job_applications USING btree (user_id);
CREATE INDEX IF NOT EXISTS idx_job_applications_status        ON job_applications USING btree (status);
CREATE INDEX IF NOT EXISTS idx_job_applications_job_offer_id  ON job_applications USING btree (job_offer_id);

-- Notification indexes
CREATE INDEX IF NOT EXISTS idx_notifications_user_id   ON notifications USING btree (user_id);
CREATE INDEX IF NOT EXISTS idx_notifications_is_read   ON notifications USING btree (is_read);
CREATE INDEX IF NOT EXISTS idx_notifications_created   ON notifications USING btree (created_at DESC);


-- =================================================================
-- Confirmation
-- =================================================================
DO $$
BEGIN
    RAISE NOTICE '✅  Job Intelligent database initialized successfully';
    RAISE NOTICE '📋  Tables: companies, job_offers, skills, users, user_profiles, user_timeline, user_education, user_social_links, resumes, recommendation_runs, recommendation_items, saved_jobs, job_applications, notifications';
    RAISE NOTICE '🔑  Indexes: GIN on skills[], B-TREE on key columns, full lifecycle coverage';
END $$;
