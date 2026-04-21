from __future__ import annotations

import numpy as np

from recommendation.base_encoder import AbstractEncoder
from recommendation.search.faiss_index import FAISSIndex


class SimilaritySearch:
    """High-level similarity search that maps FAISS hits back to job IDs."""

    def __init__(self, index: FAISSIndex, encoder: AbstractEncoder, job_ids: np.ndarray):
        self._index = index
        self._encoder = encoder
        self._job_ids = np.asarray(job_ids, dtype=np.int64)

    def search(self, query_text: str, k: int = 10) -> list[dict[str, float | int]]:
        vecs = self._encoder.encode([query_text])
        scores, idx = self._index.search(vecs[0], k)

        results: list[dict[str, float | int]] = []
        for i, s in zip(idx, scores):
            if i < 0:
                continue
            if i >= len(self._job_ids):
                continue

            score = float(s)
            if score < 0.0:
                score = 0.0
            elif score > 1.0:
                score = 1.0

            results.append({"job_id": int(self._job_ids[i]), "score": score})

        return results
