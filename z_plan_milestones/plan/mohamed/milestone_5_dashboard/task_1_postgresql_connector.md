# Milestone 5 · Task 1 — PostgreSQL Connector in Power BI

**Owner:** Mohamed  
**Phase:** Phase 5 — Power BI Dashboard  
**Branch:** `mohamed`  
**Week(s):** W9

---

## 🎯 Objective

Configure a live PostgreSQL data connection in Power BI Desktop and create the base queries.

---

## ✅ Prerequisites

- Power BI Desktop installed (Windows)
- PostgreSQL ODBC driver installed
- Database populated with jobs

---

## 🛠️ Step-by-Step Implementation

### 1. Install PostgreSQL ODBC driver
Download npgsql or the official psqlODBC driver from:
https://www.postgresql.org/ftp/odbc/versions/

### 2. Connect in Power BI
1. Open Power BI Desktop
2. Home > Get Data > PostgreSQL database
3. Server: `localhost`, Database: `job_intelligent`
4. Import mode: DirectQuery (for live data) or Import (for performance)

### 3. Write queries in `dashboard/queries/powerbi_queries.sql`
```sql
-- Query 1: Jobs overview
SELECT jo.id, jo.title, jo.location, jo.source,
       jo.salary_min, jo.salary_max, jo.created_at,
       c.name AS company_name,
       array_length(jo.skills, 1) AS skill_count
FROM job_offers jo
LEFT JOIN companies c ON jo.company_id = c.id;

-- Query 2: Skills frequency
SELECT unnest(skills) AS skill, COUNT(*) AS frequency
FROM job_offers
GROUP BY skill
ORDER BY frequency DESC
LIMIT 50;

-- Query 3: Monthly job volume
SELECT DATE_TRUNC('month', created_at) AS month,
       source, COUNT(*) AS job_count
FROM job_offers
GROUP BY month, source
ORDER BY month;
```

---

## 🔀 Git Commands

```bash
# Start work
git checkout mohamed
git pull origin mohamed
git pull origin main

git add dashboard/queries/powerbi_queries.sql
git commit -m "docs(dashboard): PostgreSQL queries for Power BI data connection"


# Push & open PR if milestone complete
git push origin mohamed
```

---

## ✔️ Done Criteria

- [ ] Power BI connects to PostgreSQL without errors
- [ ] All 3 queries return data
- [ ] Power Query editor shows correct column types

---

## 📝 Notes

If using DirectQuery, indexes on `created_at` and `source` are critical for performance.
