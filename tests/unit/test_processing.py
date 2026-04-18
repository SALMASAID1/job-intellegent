"""
Unit Tests — Processing Pipeline (Phase 2)

Tests:
    - BaseProcessor ABC enforcement
    - ProcessingPipeline chaining
    - DataCleaner (dedup, missing fields, whitespace)
    - JobNormalizer (title + location mapping)
"""

import sys
import os
import pytest
import pandas as pd

# Ensure project root is on path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from processing.base_processor import BaseProcessor
from processing.pipeline import ProcessingPipeline
from processing.cleaner import DataCleaner


# ─────────────────────────────────────────────
# BaseProcessor Tests
# ─────────────────────────────────────────────
class TestBaseProcessor:
    def test_cannot_instantiate_abstract(self):
        """BaseProcessor is ABC — cannot be instantiated directly."""
        with pytest.raises(TypeError):
            BaseProcessor()

    def test_subclass_must_implement_process(self):
        """Subclass without process() raises TypeError."""
        class BadProcessor(BaseProcessor):
            pass
        with pytest.raises(TypeError):
            BadProcessor()

    def test_subclass_with_process_works(self):
        """Subclass with process() can be instantiated."""
        class GoodProcessor(BaseProcessor):
            def process(self, df):
                return df
        proc = GoodProcessor()
        assert repr(proc) == "GoodProcessor"


# ─────────────────────────────────────────────
# ProcessingPipeline Tests
# ─────────────────────────────────────────────
class TestProcessingPipeline:
    def test_empty_pipeline_passthrough(self):
        """Empty pipeline returns data unchanged."""
        pipeline = ProcessingPipeline([])
        df = pd.DataFrame({"title": ["Data Engineer"]})
        result = pipeline.run(df)
        assert result.equals(df)

    def test_pipeline_chains_processors(self):
        """Processors run sequentially and accumulate changes."""
        class AddColumn(BaseProcessor):
            def __init__(self, col, val):
                self.col = col
                self.val = val
            def process(self, df):
                df[self.col] = self.val
                return df

        pipeline = ProcessingPipeline([
            AddColumn("a", 1),
            AddColumn("b", 2),
        ])
        df = pd.DataFrame({"x": [10]})
        result = pipeline.run(df)
        assert "a" in result.columns
        assert "b" in result.columns
        assert result["a"].iloc[0] == 1
        assert result["b"].iloc[0] == 2

    def test_pipeline_row_reduction(self):
        """Pipeline correctly handles row reduction."""
        class DropFirstRow(BaseProcessor):
            def process(self, df):
                return df.iloc[1:]

        pipeline = ProcessingPipeline([DropFirstRow()])
        df = pd.DataFrame({"v": [1, 2, 3]})
        result = pipeline.run(df)
        assert len(result) == 2


# ─────────────────────────────────────────────
# DataCleaner Tests
# ─────────────────────────────────────────────
class TestDataCleaner:
    @pytest.fixture
    def sample_df(self):
        return pd.DataFrame({
            "title": ["Data Engineer", "Data Scientist", "Data Engineer", None],
            "company": ["ACME", "Beta Corp", "ACME", "Gamma"],
            "location": ["Paris", "Lyon", "Paris", "Marseille"],
            "source": ["indeed", "linkedin", "indeed", "google"],
            "description": ["Build pipelines", "ML models", "Build pipelines", "Analytics"],
        })

    def test_drops_missing_required(self, sample_df):
        """Rows with missing required fields are dropped."""
        cleaner = DataCleaner()
        result = cleaner.process(sample_df)
        # Row 4 has title=None, should be dropped
        assert len(result) <= 3
        assert result["title"].isna().sum() == 0

    def test_removes_duplicates(self, sample_df):
        """Duplicate rows by (title, company, location) are removed."""
        cleaner = DataCleaner()
        result = cleaner.process(sample_df)
        # Row 1 and 3 are dupes (same title, company, location)
        assert len(result) == 2

    def test_strips_whitespace(self):
        """Text fields are stripped and whitespace normalized."""
        df = pd.DataFrame({
            "title": ["  Data   Engineer  "],
            "company": [" ACME  Corp "],
            "source": ["indeed"],
            "location": ["Paris"],
        })
        cleaner = DataCleaner()
        result = cleaner.process(df)
        assert result["title"].iloc[0] == "Data Engineer"
        assert result["company"].iloc[0] == "ACME Corp"

    def test_dedup_by_job_id_if_present(self):
        """If job_id column exists, dedup uses it instead of composite key."""
        df = pd.DataFrame({
            "job_id": ["abc123", "abc123", "def456"],
            "title": ["Data Engineer", "DE", "Data Scientist"],
            "company": ["A", "B", "C"],
            "location": ["Paris", "Lyon", "Paris"],
            "source": ["indeed", "linkedin", "google"],
        })
        cleaner = DataCleaner()
        result = cleaner.process(df)
        assert len(result) == 2


# ─────────────────────────────────────────────
# JobNormalizer Tests
# ─────────────────────────────────────────────
class TestJobNormalizer:
    @pytest.fixture
    def normalizer(self):
        from processing.normalizer import JobNormalizer
        return JobNormalizer()

    def test_normalizes_known_title(self, normalizer):
        """Known title variants map to canonical form."""
        df = pd.DataFrame({
            "title": ["ingénieur data", "ML Engineer", "data analyst"],
            "location": ["Paris", "Lyon", "Marseille"],
        })
        result = normalizer.process(df)
        assert result["title"].iloc[0] == "Data Engineer"
        assert result["title"].iloc[1] == "Machine Learning Engineer"
        assert result["title"].iloc[2] == "Data Analyst"

    def test_unknown_title_passes_through(self, normalizer):
        """Unknown titles pass through as title-case."""
        df = pd.DataFrame({
            "title": ["chef de projet digital"],
            "location": ["Paris"],
        })
        result = normalizer.process(df)
        assert result["title"].iloc[0] == "Chef De Projet Digital"

    def test_normalizes_known_location(self, normalizer):
        """Known location variants map to standard names."""
        df = pd.DataFrame({
            "title": ["Test"],
            "location": ["Paris 8e"],
        })
        result = normalizer.process(df)
        assert result["location"].iloc[0] == "Paris"

    def test_remote_location(self, normalizer):
        """Remote/teletravail maps to 'Remote'."""
        df = pd.DataFrame({
            "title": ["Test"],
            "location": ["Télétravail"],
        })
        result = normalizer.process(df)
        assert result["location"].iloc[0] == "Remote"

    def test_unknown_location_passes_through(self, normalizer):
        """Unknown locations pass through unchanged."""
        df = pd.DataFrame({
            "title": ["Test"],
            "location": ["Perpignan"],
        })
        result = normalizer.process(df)
        assert result["location"].iloc[0] == "Perpignan"


# ─────────────────────────────────────────────
# Salary Parsing Tests
# ─────────────────────────────────────────────
class TestSalaryParsing:
    def test_france_travail_monthly_single(self):
        from processing.salary_parser import parse_salary_range

        mn, mx = parse_salary_range("Mensuel de 2150.0 Euros sur 12.0 mois")
        assert mn == 25800.0
        assert mx == 25800.0

    def test_france_travail_annual_range(self):
        from processing.salary_parser import parse_salary_range

        mn, mx = parse_salary_range(
            "Annuel de 40000.0 Euros à 60000.0 Euros sur 12.0 mois"
        )
        assert mn == 40000.0
        assert mx == 60000.0

    def test_decimal_comma(self):
        from processing.salary_parser import parse_salary_range

        mn, mx = parse_salary_range("Mensuel de 2 150,50 Euros")
        assert mn == 25806.0
        assert mx == 25806.0

    def test_k_range(self):
        from processing.salary_parser import parse_salary_range

        mn, mx = parse_salary_range("€60K-€80K a year")
        assert mn == 60000.0
        assert mx == 80000.0

    def test_google_jobs_hourly_range(self):
        from processing.salary_parser import parse_salary_range

        mn, mx = parse_salary_range("14 € à 16 € l'heure")
        assert mn == 25480.0
        assert mx == 29120.0

    def test_google_jobs_hourly_single_decimal_comma(self):
        from processing.salary_parser import parse_salary_range

        mn, mx = parse_salary_range("6,45 € l'heure")
        assert mn == 11739.0
        assert mx == 11739.0

    def test_google_jobs_daily(self):
        from processing.salary_parser import parse_salary_range

        mn, mx = parse_salary_range("575 € par jour")
        assert mn == 126500.0
        assert mx == 126500.0

    def test_google_jobs_monthly_k_range(self):
        from processing.salary_parser import parse_salary_range

        mn, mx = parse_salary_range("2,8 k € à 3,2 k € par mois")
        assert mn == 33600.0
        assert mx == 38400.0

    def test_usd_hourly_word_currency(self):
        from processing.salary_parser import parse_salary_range

        mn, mx = parse_salary_range("18 dollar per hour")
        assert mn == 32760.0
        assert mx == 32760.0

    def test_can_disable_annualisation(self):
        from processing.salary_parser import parse_salary_range

        mn, mx = parse_salary_range("14 € à 16 € l'heure", annualize=False)
        assert mn == 14.0
        assert mx == 16.0

    def test_empty_or_none(self):
        from processing.salary_parser import parse_salary_range

        assert parse_salary_range(None) == (None, None)
        assert parse_salary_range("") == (None, None)
