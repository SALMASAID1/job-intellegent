# Milestone 4 · Task 2 — EmbeddingGenerator

**Owner:** Mohamed  
**Phase:** Phase 4 — Recommendation Engine  
**Branch:** `mohamed`  
**Week(s):** W3-W4

---

## 🎯 Objective

Batch-encode all job offers from the database and persist embeddings as a numpy array.

---

## ✅ Prerequisites

- Task 1 complete (BertEncoder)
- Database populated with jobs (Salma Phase 3)
- `pip install numpy`

---

## 🛠️ Step-by-Step Implementation

### 1. `recommendation/embeddings/embedding_generator.py`
```python
import numpy as np
import logging
from pathlib import Path
from recommendation.embeddings.bert_encoder import BertEncoder
from database.connection import SessionFactory
from database.repositories.job_repository import JobRepository

logger = logging.getLogger(__name__)

class EmbeddingGenerator:
    def __init__(self, encoder: BertEncoder | None = None,
                 output_dir: str = "data/embeddings/"):
        self._encoder = encoder or BertEncoder()
        self._output_dir = Path(output_dir)
        self._output_dir.mkdir(parents=True, exist_ok=True)

    def generate_all(self, batch_size: int = 64) -> np.ndarray:
        session = SessionFactory.get_session()
        repo = JobRepository(session)
        jobs = repo.get_all(limit=10_000)

        texts = [f"{j.title} {j.description or ''}" for j in jobs]
        ids   = [j.id for j in jobs]

        logger.info(f"Encoding {len(texts)} jobs in batches of {batch_size}")
        embeddings = self._encoder.encode(texts, batch_size=batch_size)

        np.save(self._output_dir / "job_embeddings.npy", embeddings)
        np.save(self._output_dir / "job_ids.npy", np.array(ids))

        logger.info(f"Saved embeddings to {self._output_dir}")
        return embeddings

if __name__ == "__main__":
    gen = EmbeddingGenerator()
    embs = gen.generate_all()
    print(f"Generated {embs.shape[0]} embeddings of dim {embs.shape[1]}")
```

### 2. Run
```bash
python -m recommendation.embeddings.embedding_generator
ls data/embeddings/   # job_embeddings.npy, job_ids.npy
```

---

## 🔀 Git Commands

```bash
# Start work
git checkout mohamed
git pull origin mohamed
git pull origin main

git add recommendation/embeddings/embedding_generator.py
git commit -m "feat(ml): EmbeddingGenerator with batched encoding and .npy persistence"


# Push & open PR if milestone complete
git push origin mohamed
```

---

## ✔️ Done Criteria

- [ ] `job_embeddings.npy` saved to `data/embeddings/`
- [ ] `job_ids.npy` saved for ID mapping
- [ ] Batch processing does not OOM for 5000+ jobs

---

## 📝 Notes

Run regeneration whenever new jobs are loaded by Salma's ETL pipeline.
