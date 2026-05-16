from __future__ import annotations

from dataclasses import dataclass
from typing import Any


def _clamp01(value: float) -> float:
	return max(0.0, min(float(value), 1.0))


@dataclass(frozen=True)
class ScoringWeights:
	semantic: float = 0.60
	skills: float = 0.30
	location: float = 0.10

	def __post_init__(self) -> None:
		total = float(self.semantic) + float(self.skills) + float(self.location)
		if abs(total - 1.0) > 1e-6:
			raise ValueError(f"ScoringWeights must sum to 1.0 (got {total})")


class MatchScorer:
	"""Computes a weighted match score between a profile and a job."""

	def __init__(self, weights: ScoringWeights | None = None):
		self._w = weights or ScoringWeights()

	def score(
		self,
		profile: dict[str, Any],
		job: dict[str, Any],
		semantic_similarity: float = 0.0,
	) -> float:
		semantic_similarity = _clamp01(semantic_similarity)
		skill_score = self._skill_overlap(profile, job)
		location_score = self._location_match(profile, job)

		total = (
			self._w.semantic * semantic_similarity
			+ self._w.skills * skill_score
			+ self._w.location * location_score
		)

		return round(_clamp01(total), 4)

	def _skill_overlap(self, profile: dict[str, Any], job: dict[str, Any]) -> float:
		p_raw = profile.get("skills") or []
		j_raw = job.get("skills") or []

		p_skills = {str(s).lower().strip() for s in p_raw if str(s).strip()}
		j_skills = {str(s).lower().strip() for s in j_raw if str(s).strip()}

		if not p_skills or not j_skills:
			return 0.0

		# Calculate how much of the JOB requirements are met by the PROFILE
		return len(p_skills & j_skills) / len(j_skills)

	def _location_match(self, profile: dict[str, Any], job: dict[str, Any]) -> float:
		p_loc = (profile.get("location") or "").strip().lower()
		j_loc = (job.get("location") or "").strip().lower()

		if not p_loc or not j_loc:
			return 0.5

		return 1.0 if (p_loc in j_loc or j_loc in p_loc) else 0.0

