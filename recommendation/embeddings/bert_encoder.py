from __future__ import annotations

from typing import List

import numpy as np
from sentence_transformers import SentenceTransformer

from recommendation.base_encoder import AbstractEncoder


class BertEncoder(AbstractEncoder):
    """Multilingual sentence encoder for job descriptions."""

    MODEL_NAME = "paraphrase-multilingual-MiniLM-L12-v2"

    def __init__(self, model_name: str | None = None) -> None:
        self._model = SentenceTransformer(model_name or self.MODEL_NAME)

    def encode(self, texts: List[str], batch_size: int = 32) -> np.ndarray:
        if not texts:
            return np.empty((0, self.get_dimension()), dtype=np.float32)

        embeddings = self._model.encode(
            texts,
            batch_size=batch_size,
            show_progress_bar=True,
            normalize_embeddings=True,  # cosine-ready
            convert_to_numpy=True,
        )

        # FAISS expects float32; sentence-transformers usually returns float32,
        # but we normalize the dtype explicitly.
        return np.asarray(embeddings, dtype=np.float32)

    def get_dimension(self) -> int:
        return int(self._model.get_sentence_embedding_dimension())
