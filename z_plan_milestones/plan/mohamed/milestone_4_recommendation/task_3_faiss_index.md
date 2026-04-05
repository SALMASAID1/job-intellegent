# Milestone 4 · Task 3 — FAISS Index & Similarity Search

**Owner:** Mohamed  
**Phase:** Phase 4 — Recommendation Engine  
**Branch:** `mohamed`  
**Week(s):** W5-W6

---

## 🎯 Objective

Build a FAISS vector index for fast approximate nearest-neighbour search over job embeddings.

---

## ✅ Prerequisites

- `pip install faiss-cpu==1.7.*`
- `job_embeddings.npy` available from Task 2

---

## 🛠️ Step-by-Step Implementation

### 1. `recommendation/search/faiss_index.py`
```python
import faiss
import numpy as np
from pathlib import Path

class FAISSIndex:
    def __init__(self, dimension: int = 384):
        self._dim = dimension
        self._index: faiss.Index | None = None

    def build(self, embeddings: np.ndarray) -> None:
        """Build IndexFlatIP (inner product = cosine for normalised vecs)."""
        self._index = faiss.IndexFlatIP(self._dim)
        self._index.add(embeddings.astype("float32"))

    def save(self, path: str) -> None:
        faiss.write_index(self._index, path)

    def load(self, path: str) -> None:
        self._index = faiss.read_index(path)

    def search(self, query: np.ndarray, k: int = 10):
        scores, indices = self._index.search(
            query.astype("float32").reshape(1, -1), k
        )
        return scores[0].tolist(), indices[0].tolist()
```

### 2. `recommendation/search/similarity_search.py`
```python
import numpy as np
from recommendation.search.faiss_index import FAISSIndex
from recommendation.embeddings.bert_encoder import BertEncoder

class SimilaritySearch:
    def __init__(self, index: FAISSIndex, encoder: BertEncoder,
                 job_ids: np.ndarray):
        self._index = index
        self._encoder = encoder
        self._job_ids = job_ids

    def search(self, query_text: str, k: int = 10):
        vec = self._encoder.encode([query_text])
        scores, idx = self._index.search(vec[0], k)
        return [
            {"job_id": int(self._job_ids[i]), "score": float(s)}
            for i, s in zip(idx, scores) if i >= 0
        ]
```

### 3. Build and test
```bash
python -c "
import numpy as np
from recommendation.search.faiss_index import FAISSIndex
embs = np.load('data/embeddings/job_embeddings.npy')
idx = FAISSIndex()
idx.build(embs)
idx.save('data/embeddings/faiss.index')
print('Index built:', idx._index.ntotal, 'vectors')
"
```

---

## 🔀 Git Commands

```bash
# Start work
git checkout mohamed
git pull origin mohamed
git pull origin main

git add recommendation/search/
git commit -m "feat(ml): FAISS IndexFlatIP with save/load and SimilaritySearch wrapper"


# Push & open PR if milestone complete
git push origin mohamed
```

---

## ✔️ Done Criteria

- [ ] Index built from real embeddings without errors
- [ ] `faiss.index` file saved to disk
- [ ] `search()` returns k results with scores in [0, 1]
- [ ] Search completes in < 100ms for 5000+ vectors

---

## 📝 Notes

For > 100k vectors, switch to `IndexIVFFlat` with `nlist=100` for speed.
