# Milestone 5 · Task 2 — Data Model & DAX Measures

**Owner:** Mohamed  
**Phase:** Phase 5 — Power BI Dashboard  
**Branch:** `mohamed`  
**Week(s):** W9

---

## 🎯 Objective

Build the semantic model with table relationships and define key DAX measures.

---

## ✅ Prerequisites

- Task 1 complete (data imported into Power BI)

---

## 🛠️ Step-by-Step Implementation

### 1. Define relationships in Power BI
- `job_offers[company_id]` → `companies[id]` (Many-to-One)
- `job_offers[id]` → `skills_freq[job_id]` (One-to-Many via bridge)

### 2. Key DAX Measures
```dax
-- Total job listings
Total Jobs = COUNTROWS(job_offers)

-- Average max salary
Avg Max Salary = AVERAGE(job_offers[salary_max])

-- % with salary info
Salary Coverage % =
    DIVIDE(
        COUNTROWS(FILTER(job_offers, job_offers[salary_max] > 0)),
        [Total Jobs]
    )

-- Top location
Top Location =
    FIRSTNONBLANK(
        TOPN(1, VALUES(job_offers[location]),
             CALCULATE([Total Jobs])),
        1
    )

-- Jobs added last 7 days
New Jobs (7d) =
    CALCULATE([Total Jobs],
        DATESINPERIOD(job_offers[created_at], TODAY(), -7, DAY)
    )
```

### 3. Document in `dashboard/queries/powerbi_queries.sql`
Add DAX measures as comments for version control reference.

---

## 🔀 Git Commands

```bash
# Start work
git checkout mohamed
git pull origin mohamed
git pull origin main

git add dashboard/queries/powerbi_queries.sql
git commit -m "docs(dashboard): DAX measures documented in queries file"


# Push & open PR if milestone complete
git push origin mohamed
```

---

## ✔️ Done Criteria

- [ ] All 5 DAX measures working correctly
- [ ] Relationships without circular dependencies
- [ ] Model validates with no errors in Power BI

---

## 📝 Notes

Always use `CALCULATE` + `FILTER` instead of `COUNTIF` for DAX best practices.
