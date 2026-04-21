# Milestone 5 · Task 4 — API Integration via Python Visual

**Owner:** Mohamed  
**Phase:** Phase 5 — Power BI Dashboard  
**Branch:** `mohamed`  
**Week(s):** W10

---

## 🎯 Objective

Connect a user interface to the FastAPI recommendation endpoint.

This milestone already includes a Power BI path (Python visual). If the final deliverable is a **web UI (React)** with **resume upload**, use Tasks 5–6 in this same milestone:

- Task 5: Resume/CV Parsing API
- Task 6: React Web UI (Upload Resume → Recommendations)

---

## ✅ Prerequisites

- FastAPI service running (Task 5 from Milestone 4)

For the Power BI integration path:
- Python visual enabled in Power BI (Options > Security > Enable Python visuals)

For the React + resume upload path:
- `POST /api/v1/resume/parse` implemented (Task 5)

---

## 🛠️ Step-by-Step Implementation

### 1. Enable Python Visuals in Power BI
Options > Security > Enable Python visuals (requires Python 3.9+ on machine)

### 2. Python Visual Code
```python
# In Power BI Python visual editor:
import requests
import pandas as pd

# dataset is the Power BI selected skills from slicer
selected_skills = dataset["skill"].dropna().tolist()[:10]

try:
    response = requests.post(
        "http://localhost:8000/api/v1/recommend",
        json={"skills": selected_skills, "location": "France"},
        timeout=5
    )
    jobs = pd.DataFrame(response.json()["jobs"])
    print(jobs[["title", "company", "location", "score"]].to_string(index=False))
except Exception as e:
    print(f"API error: {e}")
```

### 3. Alternative: Use Power Query to call REST API
```m
// Power Query M code
let
    body = "{""skills"": [""Python"", ""SQL""]}",
    response = Web.Contents(
        "http://localhost:8000/api/v1/recommend",
        [Headers=[#"Content-Type"="application/json"],
         Content=Text.ToBinary(body)]
    ),
    json = Json.Document(response),
    jobs = Table.FromList(json[jobs], Splitter.SplitByNothing())
in
    jobs
```

---

## 🌐 Alternative UI (React)

If your final interface is a web app (React):

- Use `POST /api/v1/resume/parse` to extract skills from the uploaded file
- Then call `POST /api/v1/recommend` with the extracted/edited profile

See: Task 5 + Task 6 for the detailed implementation plan.

## 🔀 Git Commands

```bash
# Start work
git checkout mohamed
git pull origin mohamed
git pull origin main

git add dashboard/visuals/python_visuals/
git commit -m "feat(dashboard): Python visual for live API recommendation integration"
git push origin mohamed


# Push & open PR if milestone complete
git push origin mohamed
```

---

## ✔️ Done Criteria

- [ ] Python visual calls API and shows results
- [ ] Error handling if API is unavailable
- [ ] Results update when skill slicer changes

---

## 📝 Notes

For the academic demo, keep the FastAPI server running in a terminal while presenting.
