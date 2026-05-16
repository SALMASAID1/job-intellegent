from __future__ import annotations

import os
from pathlib import Path

import numpy as np

from recommendation.search.faiss_index import FAISSIndex


def main() -> None:
    embeddings_dir = Path(os.getenv("EMBEDDINGS_DIR", "data/embeddings"))
    embeddings_path = embeddings_dir / "job_embeddings.npy"
    index_path = embeddings_dir / "faiss.index"

    embeddings = np.load(embeddings_path)
    if embeddings.ndim != 2:
        raise ValueError(f"Expected a 2D embeddings array, got shape={embeddings.shape}")

    index = FAISSIndex(dimension=int(embeddings.shape[1]))
    index.build(embeddings)
    index.save(index_path)

    print(f"Saved FAISS index to {index_path} (ntotal={index.ntotal}, dim={index.dimension})")


if __name__ == "__main__":
    main()
