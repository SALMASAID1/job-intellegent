from __future__ import annotations

from pathlib import Path

import numpy as np

_FAISS_IMPORT_ERROR: Exception | None = None

try:
    import faiss  # type: ignore
except Exception as exc:  # pragma: no cover
    faiss = None
    _FAISS_IMPORT_ERROR = exc


class FAISSIndex:
    """FAISS index wrapper.

    Uses IndexFlatIP (inner product). When vectors are L2-normalized, inner
    product is equivalent to cosine similarity.
    """

    def __init__(self, dimension: int = 384) -> None:
        self._dim = int(dimension)
        self._index = None

    @staticmethod
    def _require_faiss():
        if faiss is None:
            msg = (
                "faiss is required for vector search. Install faiss-cpu "
                "(e.g. 'pip install faiss-cpu')."
            )
            if _FAISS_IMPORT_ERROR is not None:
                msg = f"{msg} (import error: {_FAISS_IMPORT_ERROR})"
            raise ImportError(msg) from _FAISS_IMPORT_ERROR

    @property
    def dimension(self) -> int:
        return self._dim

    @property
    def ntotal(self) -> int:
        if self._index is None:
            return 0
        return int(self._index.ntotal)

    def build(self, embeddings: np.ndarray) -> None:
        """Build IndexFlatIP and add embeddings."""

        self._require_faiss()

        if embeddings.ndim != 2:
            raise ValueError("embeddings must be a 2D array of shape (N, D)")
        if embeddings.shape[1] != self._dim:
            raise ValueError(
                f"Embedding dimension mismatch: expected {self._dim}, got {embeddings.shape[1]}"
            )

        self._index = faiss.IndexFlatIP(self._dim)
        self._index.add(np.asarray(embeddings, dtype=np.float32))

    def save(self, path: str | Path) -> None:
        self._require_faiss()

        if self._index is None:
            raise RuntimeError("Index is not built/loaded")

        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        faiss.write_index(self._index, str(path))

    def load(self, path: str | Path) -> None:
        self._require_faiss()

        path = Path(path)
        self._index = faiss.read_index(str(path))
        self._dim = int(self._index.d)

    def search(self, query: np.ndarray, k: int = 10) -> tuple[list[float], list[int]]:
        """Search the index.

        Args:
            query: Query vector of shape (D,) or (1, D)
            k: Number of neighbors

        Returns:
            (scores, indices)
        """

        if self._index is None:
            raise RuntimeError("Index is not built/loaded")

        q = np.asarray(query, dtype=np.float32)
        if q.ndim == 1:
            q = q.reshape(1, -1)

        scores, indices = self._index.search(q, int(k))
        return scores[0].tolist(), indices[0].tolist()
