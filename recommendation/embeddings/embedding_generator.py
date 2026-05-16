"""Embedding generation utilities.

This module implements Milestone 4 · Task 2.

It batch-encodes job offers from the database into dense vectors and persists
them to disk:

- ``job_embeddings.npy``: shape (N, D)
- ``job_ids.npy``: primary keys mapping FAISS indices -> database rows
- ``faiss.index``: FAISS IndexFlatIP built from normalized embeddings

Airflow compatibility note:
The Airflow image intentionally doesn't ship heavy ML deps (torch,
sentence-transformers, faiss). The ETL DAG calls ``EmbeddingGenerator().generate_and_save()``;
that method is implemented to **log and exit successfully** if optional ML deps
are missing, so the DAG doesn't fail.
"""

from __future__ import annotations

import logging
import os
from pathlib import Path

import numpy as np

from database.connection import SessionFactory
from database.repositories.job_repository import JobRepository
from recommendation.base_encoder import AbstractEncoder


logger = logging.getLogger(__name__)


class EmbeddingGenerator:
    """Generate and persist job embeddings.

    The default encoder is :class:`~recommendation.embeddings.bert_encoder.BertEncoder`.
    The import is done lazily so that Airflow can import this module without the
    heavy ML dependencies installed.
    """

    JOB_EMBEDDINGS_FILENAME = "job_embeddings.npy"
    JOB_IDS_FILENAME = "job_ids.npy"
    FAISS_INDEX_FILENAME = "faiss.index"

    def __init__(
        self,
        encoder: AbstractEncoder | None = None,
        output_dir: str | os.PathLike | None = None,
    ) -> None:
        self._encoder = encoder
        self.output_dir = Path(output_dir or os.getenv("EMBEDDINGS_DIR", "data/embeddings"))

    def _get_encoder(self) -> AbstractEncoder:
        if self._encoder is not None:
            return self._encoder

        # Lazy import: keeps Airflow functional without sentence-transformers.
        from recommendation.embeddings.bert_encoder import BertEncoder

        self._encoder = BertEncoder()
        return self._encoder

    @staticmethod
    def _job_to_text(job) -> str:
        title = (getattr(job, "title", "") or "").strip()
        description = (getattr(job, "description", "") or "").strip()
        return f"{title} {description}".strip()

    def _load_jobs(self, limit: int | None = None) -> tuple[list[str], np.ndarray]:
        session = SessionFactory.get_session()
        try:
            repo = JobRepository(session)
            jobs = repo.get_all_for_embedding()
            if limit is not None:
                jobs = jobs[: max(int(limit), 0)]

            texts: list[str] = []
            ids: list[int] = []
            for job in jobs:
                texts.append(self._job_to_text(job))
                ids.append(int(job.id))
        finally:
            session.close()

        return texts, np.asarray(ids, dtype=np.int64)

    def _build_and_save_faiss_index(self, embeddings: np.ndarray) -> None:
        """Build and persist a FAISS index when dependencies are available."""

        try:
            from recommendation.search.faiss_index import FAISSIndex
        except Exception as exc:  # pragma: no cover
            logger.warning("FAISS index module not available; skipping (%s)", exc)
            return

        try:
            dim = int(embeddings.shape[1])
            index = FAISSIndex(dimension=dim)
            index.build(embeddings)
            index_path = self.output_dir / self.FAISS_INDEX_FILENAME
            index.save(index_path)
            logger.info("Saved FAISS index to %s (ntotal=%s)", index_path, index.ntotal)
        except ImportError as exc:
            logger.warning("FAISS not available; skipping index build (%s)", exc)
        except Exception:
            logger.exception("FAISS index build failed; skipping")

    def generate_all(self, batch_size: int = 64, limit: int | None = None) -> np.ndarray:
        """Encode job offers and persist artifacts to ``output_dir``.

        Returns:
            A numpy array of embeddings with shape (N, D).
        """

        self.output_dir.mkdir(parents=True, exist_ok=True)

        texts, ids = self._load_jobs(limit=limit)
        if not texts:
            logger.warning("No jobs found for embedding generation")
            empty = np.empty((0, self._get_encoder().get_dimension()), dtype=np.float32)
            np.save(self.output_dir / self.JOB_EMBEDDINGS_FILENAME, empty)
            np.save(self.output_dir / self.JOB_IDS_FILENAME, ids)
            self._build_and_save_faiss_index(empty)
            return empty

        encoder = self._get_encoder()
        logger.info("Encoding %s jobs in batches of %s", len(texts), batch_size)

        embeddings = encoder.encode(texts, batch_size=batch_size)
        embeddings = np.asarray(embeddings, dtype=np.float32)

        np.save(self.output_dir / self.JOB_EMBEDDINGS_FILENAME, embeddings)
        np.save(self.output_dir / self.JOB_IDS_FILENAME, ids)

        self._build_and_save_faiss_index(embeddings)

        logger.info(
            "Saved %s (%s) and %s (%s) to %s",
            self.JOB_EMBEDDINGS_FILENAME,
            tuple(embeddings.shape),
            self.JOB_IDS_FILENAME,
            tuple(ids.shape),
            self.output_dir,
        )
        return embeddings

    def generate_and_save(self, batch_size: int = 64, limit: int | None = None) -> None:
        """Airflow-safe wrapper.

        Never raises on missing optional ML deps; logs and exits successfully.
        """

        try:
            _ = self.generate_all(batch_size=batch_size, limit=limit)
        except ImportError:
            logger.warning(
                "Optional ML dependencies are missing (torch/sentence-transformers/faiss). "
                "Skipping embedding generation."
            )
        except Exception:
            logger.exception("Embedding generation failed; skipping")


if __name__ == "__main__":
    gen = EmbeddingGenerator()
    embs = gen.generate_all()
    print(f"Generated {embs.shape[0]} embeddings of dim {embs.shape[1]}")
