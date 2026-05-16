-- ==========================================================
-- Milestone 5: PostgreSQL Queries for Power BI
-- ==========================================================

-- Query 1: Jobs overview
-- This query provides the core dataset for Market Overview.
SELECT jo.id, jo.title, jo.location, jo.source,
       jo.salary_min, jo.salary_max, jo.created_at,
       c.name AS company_name,
       array_length(jo.skills, 1) AS skill_count
FROM job_offers jo
LEFT JOIN companies c ON jo.company_id = c.id;

-- Query 2: Skills frequency
-- Used for the Word Cloud and Treemap visualizations.
SELECT unnest(skills) AS skill, COUNT(*) AS frequency
FROM job_offers
GROUP BY skill
ORDER BY frequency DESC
LIMIT 50;

-- Query 3: Monthly job volume
-- Used for time-series analysis.
SELECT DATE_TRUNC('month', created_at) AS month,
       source, COUNT(*) AS job_count
FROM job_offers
GROUP BY month, source
ORDER BY month;

-- ==========================================================
-- Milestone 5: DAX Measures Reference
-- Copy-paste these into Power BI Desktop "New Measure"
-- ==========================================================

/*
Total Jobs = COUNTROWS(job_offers)

Avg Max Salary = AVERAGE(job_offers[salary_max])

Salary Coverage % = 
    DIVIDE(
        COUNTROWS(FILTER(job_offers, job_offers[salary_max] > 0)),
        [Total Jobs]
    )

Top Location = 
    FIRSTNONBLANK(
        TOPN(1, VALUES(job_offers[location]), 
             CALCULATE([Total Jobs])),
        1
    )

New Jobs (7d) = 
    CALCULATE([Total Jobs], 
        DATESINPERIOD(job_offers[created_at], TODAY(), -7, DAY)
    )
*/
