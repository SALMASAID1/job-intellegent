# Milestone 5 · Task 3 — Dashboard Visualisations & Pages

**Owner:** Mohamed  
**Phase:** Phase 5 — Power BI Dashboard  
**Branch:** `mohamed`  
**Week(s):** W9-W10

---

## 🎯 Objective

Design all 4 dashboard pages with charts, slicers, and cross-filtering.

---

## ✅ Prerequisites

- Tasks 1-2 complete
- Data model and DAX measures ready

---

## 🛠️ Step-by-Step Implementation

### Page 1 — Market Overview
- KPI cards: Total Jobs, Avg Salary, New Jobs (7d)
- Clustered bar chart: Jobs by city (top 10)
- Line chart: Job postings over time by source
- Slicer: Source (Google Jobs, Indeed, LinkedIn, France-Travail)

### Page 2 — Skills Analysis
- Word cloud (custom visual): most demanded skills
- Treemap: skills by category (DATA_SKILL, ML_SKILL, TOOL)
- Table: Top 20 skills with job count and % coverage
- Slicer: Job title filter

### Page 3 — Salary Insights
- Box plot or violin chart: salary range by job title
- Scatter plot: skills count vs salary_max
- Table: min/avg/max salary by company

### Page 4 — Live Recommendations
- Python visual calling the FastAPI endpoint
- Input: skill selector (multi-select slicer)
- Output: table of top 10 recommended jobs with score

Alternative (if final deliverable is a web UI):
- React UI demo: upload resume → parse skills → request recommendations
- The React UI should call the FastAPI endpoints (see Task 5 and Task 6)

### Design guidelines
- Colour scheme: Purple (#7C3AED) for Salma's data, Blue (#2563EB) for Mohamed's features
- All pages must have a page-level filter for date range
- Enable cross-filtering between all visuals

---

## 🔀 Git Commands

```bash
# Start work
git checkout mohamed
git pull origin mohamed
git pull origin main

git add dashboard/JobIntelligent.pbix
git commit -m "feat(dashboard): 4-page Power BI dashboard with all visualisations"


# Push & open PR if milestone complete
git push origin mohamed
```

---

## ✔️ Done Criteria

- [ ] 4 pages implemented
- [ ] Cross-filtering works between all visuals
- [ ] Dashboard loads in < 5 seconds
- [ ] .pbix file committed to repo

---

## 📝 Notes

Export each page as PNG for the academic report: File > Export > Export to PNG.
