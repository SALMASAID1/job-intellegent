# Milestone 4 · Task 1 — AbstractEncoder & BertEncoder

**Owner:** Mohamed  
**Phase:** Phase 4 — Recommendation Engine  
**Branch:** `mohamed`  
**Week(s):** W1-W2

---

## 🎯 Objective

Define an abstract encoder interface and implement BertEncoder using sentence-transformers for multilingual job embeddings.

---

## ✅ Prerequisites

- `pip install sentence-transformers==2.2.* torch`
- At least 1 GB RAM available
- Task 1 (base spider) merged to main for reference

---

## 🛠️ Step-by-Step Implementation

### 1. `recommendation/base_encoder.py`
```python
from abc import ABC, abstractmethod
import numpy as np
from typing import List

class AbstractEncoder(ABC):
    """Contract for all text encoders."""

    @abstractmethod
    def encode(self, texts: List[str], batch_size: int = 32) -> np.ndarray:
        """Encode texts into fixed-size vectors."""
        ...

    @abstractmethod
    def get_dimension(self) -> int:
        """Return embedding dimension."""
        ...
```

### 2. `recommendation/embeddings/bert_encoder.py`
```python
import numpy as np
from typing import List
from sentence_transformers import SentenceTransformer
from recommendation.base_encoder import AbstractEncoder

class BertEncoder(AbstractEncoder):
    """Multilingual sentence encoder for job descriptions."""

    MODEL_NAME = "paraphrase-multilingual-MiniLM-L12-v2"

    def __init__(self, model_name: str | None = None):
        self._model = SentenceTransformer(model_name or self.MODEL_NAME)

    def encode(self, texts: List[str], batch_size: int = 32) -> np.ndarray:
        return self._model.encode(
            texts,
            batch_size=batch_size,
            show_progress_bar=True,
            normalize_embeddings=True,    # cosine-ready
            convert_to_numpy=True,
        )

    def get_dimension(self) -> int:
        return self._model.get_sentence_embedding_dimension()
```

### 3. Smoke test
```python
from recommendation.embeddings.bert_encoder import BertEncoder
enc = BertEncoder()
vecs = enc.encode(["Data Engineer with Python", "Machine Learning Scientist"])
print(vecs.shape)   # should be (2, 384)
assert vecs.shape[1] == enc.get_dimension()
```

---

## 🔀 Git Commands

```bash
# Start work
git checkout mohamed
git pull origin mohamed
git pull origin main

git checkout mohamed
git pull origin main
git add recommendation/base_encoder.py recommendation/embeddings/bert_encoder.py
git commit -m "feat(ml): AbstractEncoder + BertEncoder with sentence-transformers"


# Push & open PR if milestone complete
git push origin mohamed
```

---

## ✔️ Done Criteria

- [ ] `BertEncoder.encode()` returns numpy array of shape (N, 384)
- [ ] `normalize_embeddings=True` for cosine-ready vectors
- [ ] Smoke test passes in under 10 seconds

---

## 📝 Notes

Model is ~400 MB and auto-downloaded on first use. Cache it to avoid re-downloading.
