from __future__ import annotations

import os
from pathlib import Path

import numpy as np
from fastapi import HTTPException

from api.db import get_db
from recommendation.embeddings.bert_encoder import BertEncoder
from recommendation.scoring.match_scorer import MatchScorer
from recommendation.search.faiss_index import FAISSIndex
from recommendation.search.similarity_search import SimilaritySearch


_search: SimilaritySearch | None = None
_scorer: MatchScorer | None = None


def _maybe_build_index(index_path: Path, embeddings_dir: Path) -> None:
	"""Build a FAISS index from persisted job embeddings when missing."""
	if index_path.exists():
		return

	embeddings_path = embeddings_dir / "job_embeddings.npy"
	if not embeddings_path.exists():
		return

	embeddings = np.load(embeddings_path)
	if embeddings.ndim != 2:
		raise ValueError(f"Expected a 2D embeddings array, got shape={embeddings.shape}")

	index = FAISSIndex(dimension=int(embeddings.shape[1]))
	index.build(embeddings)
	index.save(index_path)


def _build_search() -> SimilaritySearch:
	embeddings_dir = Path(os.getenv("EMBEDDINGS_DIR", "data/embeddings"))
	index_path = Path(os.getenv("FAISS_INDEX_PATH", embeddings_dir / "faiss.index"))
	job_ids_path = embeddings_dir / "job_ids.npy"

	_maybe_build_index(index_path=index_path, embeddings_dir=embeddings_dir)

	if not index_path.exists():
		raise FileNotFoundError(f"FAISS index file not found: {index_path}")
	if not job_ids_path.exists():
		raise FileNotFoundError(f"job_ids file not found: {job_ids_path}")

	encoder = BertEncoder()
	index = FAISSIndex(dimension=encoder.get_dimension())
	index.load(index_path)
	job_ids = np.load(job_ids_path)
	return SimilaritySearch(index=index, encoder=encoder, job_ids=job_ids)


def get_search() -> SimilaritySearch:
	global _search
	if _search is None:
		try:
			_search = _build_search()
		except (FileNotFoundError, ImportError) as exc:
			raise HTTPException(
				status_code=503,
				detail=(
					"Recommendation index is not available. "
					"Run embedding generation + FAISS index build first. "
					f"({exc})"
				),
			) from exc

	return _search


def get_scorer() -> MatchScorer:
	global _scorer
	if _scorer is None:
		_scorer = MatchScorer()
	return _scorer

