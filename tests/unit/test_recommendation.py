"""Unit Tests — Recommendation Engine (Phase 4)

Tests:
	- ScoringWeights validation
	- MatchScorer scoring logic and edge cases
"""

import os
import sys

import pytest

# Ensure project root is on path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from recommendation.scoring.match_scorer import MatchScorer, ScoringWeights


class TestScoringWeights:
	def test_weights_must_sum_to_one(self):
		with pytest.raises(ValueError, match="sum to 1.0"):
			ScoringWeights(semantic=0.5, skills=0.5, location=0.5)


class TestMatchScorer:
	def test_score_in_range_even_with_bad_semantic(self):
		scorer = MatchScorer()
		profile = {"skills": ["Python"], "location": "Paris"}
		job = {"skills": ["Python"], "location": "Paris"}

		assert 0.0 <= scorer.score(profile, job, semantic_similarity=-10) <= 1.0
		assert 0.0 <= scorer.score(profile, job, semantic_similarity=10) <= 1.0

	def test_perfect_match_is_one(self):
		scorer = MatchScorer(ScoringWeights(semantic=0.6, skills=0.3, location=0.1))
		profile = {"skills": ["Python", "SQL"], "location": "Paris"}
		job = {"skills": ["python", "sql"], "location": "Paris"}

		assert scorer.score(profile, job, semantic_similarity=1.0) == 1.0

	def test_empty_skills_gives_zero_skill_score(self):
		scorer = MatchScorer()
		profile = {"skills": [], "location": "Paris"}
		job = {"skills": ["Python"], "location": "Paris"}

		# Only semantic + location contribute (location is perfect match -> 1.0)
		assert scorer.score(profile, job, semantic_similarity=0.0) == 0.1

	def test_missing_location_defaults_to_half(self):
		scorer = MatchScorer()
		profile = {"skills": ["Python"], "location": ""}
		job = {"skills": ["Python"], "location": "Paris"}

		# semantic=0, skills overlap=1, location default=0.5
		# total = 0.3*1 + 0.1*0.5 = 0.35
		assert scorer.score(profile, job, semantic_similarity=0.0) == 0.35

	def test_location_substring_match(self):
		scorer = MatchScorer()
		profile = {"skills": [], "location": "Paris"}
		job = {"skills": [], "location": "Paris 8e"}
		assert scorer.score(profile, job, semantic_similarity=0.0) == 0.1

