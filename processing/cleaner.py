"""
Data Cleaner — Removes duplicates, handles missing values, normalises whitespace.

Cleaning steps:
1. Drop rows missing required fields (title, company, source)
2. Deduplicate by (title, company, location)
3. Strip and normalise whitespace in all text fields
"""

import logging
import re
import pandas as pd
from processing.base_processor import BaseProcessor

logger = logging.getLogger(__name__)


class DataCleaner(BaseProcessor):
    """Cleans raw scraped job data."""

    _whitespace_re = re.compile(r"\s+")

    REQUIRED_FIELDS = ["title", "company", "source"]

    def process(self, df: pd.DataFrame) -> pd.DataFrame:
        df = self._drop_missing_required(df)
        df = self._remove_duplicates(df)
        df = self._clean_text_fields(df)
        return df

    def _drop_missing_required(self, df: pd.DataFrame) -> pd.DataFrame:
        before = len(df)
        df = df.dropna(subset=self.REQUIRED_FIELDS)
        dropped = before - len(df)
        if dropped:
            logger.info(f"    DataCleaner: dropped {dropped} rows with missing required fields")
        return df

    def _remove_duplicates(self, df: pd.DataFrame) -> pd.DataFrame:
        before = len(df)
        # Primary dedup: job_id (SHA256 of URL) if present
        if "job_id" in df.columns:
            df = df.drop_duplicates(subset=["job_id"], keep="first")
        else:
            # Fallback dedup: composite key
            df = df.drop_duplicates(
                subset=["title", "company", "location"],
                keep="first"
            )
        dropped = before - len(df)
        if dropped:
            logger.info(f"    DataCleaner: removed {dropped} duplicate rows")
        return df

    def _clean_text_fields(self, df: pd.DataFrame) -> pd.DataFrame:
        object_cols = df.select_dtypes(include="object").columns
        for col in object_cols:
            df[col] = df[col].apply(self._clean_value)
        return df

    @classmethod
    def _clean_value(cls, value):
        if value is None:
            return ""

        # pandas NaN shows up as float; avoid calling pd.isna on lists/dicts
        if isinstance(value, float) and pd.isna(value):
            return ""

        if isinstance(value, str):
            return cls._whitespace_re.sub(" ", value.strip())

        return value
