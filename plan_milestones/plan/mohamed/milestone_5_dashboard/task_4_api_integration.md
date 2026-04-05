# Milestone 5 · Task 4 — API Integration via Python Visual

**Owner:** Mohamed  
**Phase:** Phase 5 — Power BI Dashboard  
**Branch:** `mohamed`  
**Week(s):** W10

---

## 🎯 Objective

Connect the Power BI dashboard to the FastAPI recommendation endpoint via a Python visual.

---

## ✅ Prerequisites

- FastAPI service running (Task 5 from Milestone 4)
- Python visual enabled in Power BI (Options > Security > Enable Python visuals)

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
