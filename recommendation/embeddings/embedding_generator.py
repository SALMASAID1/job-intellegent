"""Embedding generation utilities.

The Airflow `etl_dag` triggers an embedding/index rebuild via:

    from recommendation.embeddings.embedding_generator import EmbeddingGenerator
    EmbeddingGenerator().generate_and_save()

The full recommendation pipeline (SentenceTransformers + FAISS) is not wired up in
this repository yet, and those heavy ML dependencies are not installed in the
Airflow image by default. To keep the DAG functional, we provide a lightweight
implementation that clearly logs what happened and exits successfully.
"""

from __future__ import annotations

import logging
import os
from pathlib import Path


logger = logging.getLogger(__name__)


class EmbeddingGenerator:
    """Generates and persists embeddings/index artifacts.

    Current behavior:
    - Creates the output directory (if configured)
    - Logs a warning that embedding generation is skipped

    This keeps the Airflow `rebuild_faiss_index` task from failing while the
    recommendation module is still a stub.
    """

    def __init__(self, output_dir: str | os.PathLike | None = None) -> None:
        self.output_dir = Path(
            output_dir
            or os.getenv("EMBEDDINGS_DIR", "/opt/airflow/data/embeddings")
        )

    def generate_and_save(self) -> None:
        try:
            self.output_dir.mkdir(parents=True, exist_ok=True)
        except Exception:
            # Never fail the DAG on a directory creation problem; log and exit.
            logger.exception("Unable to create embeddings output directory")
            return

        logger.warning(
            "Embedding generation/index rebuild is not implemented; skipping. "
            "(output_dir=%s)",
            self.output_dir,
        )
