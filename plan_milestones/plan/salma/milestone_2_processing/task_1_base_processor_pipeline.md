# Milestone 2 · Task 1 — BaseProcessor & ProcessingPipeline

**Owner:** Salma  
**Phase:** Phase 2 — Processing & Cleaning  
**Branch:** `salma`  
**Week(s):** W5

---

## 🎯 Objective

Define an abstract base processor class and a pipeline orchestrator that chains processors sequentially.

---

## ✅ Prerequisites

- Scraped data available in `data/` folder
- `pip install pandas==2.1.* numpy==1.26.*`

---

## 🛠️ Step-by-Step Implementation

### 1. `processing/base_processor.py`
```python
from abc import ABC, abstractmethod
import pandas as pd

class BaseProcessor(ABC):
    """Abstract base for all data processing steps."""

    @abstractmethod
    def process(self, df: pd.DataFrame) -> pd.DataFrame:
        """Transform the dataframe and return the result."""
        ...

    def __repr__(self) -> str:
        return self.__class__.__name__
```

### 2. `processing/pipeline.py`
```python
import logging
import pandas as pd
from typing import List
from processing.base_processor import BaseProcessor

logger = logging.getLogger(__name__)

class ProcessingPipeline:
    def __init__(self, processors: List[BaseProcessor]):
        self._processors = processors

    def run(self, df: pd.DataFrame) -> pd.DataFrame:
        for step in self._processors:
            logger.info(f"Running step: {step}")
            df = step.process(df)
            logger.info(f"  → {len(df)} rows after {step}")
        return df
```

### 3. Quick validation
```python
# test pipeline composes correctly
from processing.pipeline import ProcessingPipeline
p = ProcessingPipeline([])
import pandas as pd
df = pd.DataFrame({"title": ["Data Eng"]})
assert p.run(df).equals(df)
```

---

## 🔀 Git Commands

```bash
# Start work
git checkout salma
git pull origin salma
git pull origin main

git add processing/base_processor.py processing/pipeline.py
git commit -m "feat(processing): AbstractBaseProcessor and ProcessingPipeline"


# Push & open PR if milestone complete
git push origin salma
```

---

## ✔️ Done Criteria

- [ ] `BaseProcessor` is ABC with `process()` abstractmethod
- [ ] `ProcessingPipeline.run()` chains processors in order
- [ ] Logs each step with row count

---

## 📝 Notes

The pipeline should be composable: `ProcessingPipeline([cleaner, extractor, normalizer])`.
