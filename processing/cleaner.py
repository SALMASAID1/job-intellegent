"""
Data Cleaner — Removes duplicates, handles missing values, normalises whitespace.

Cleaning steps:
1. Drop rows missing required fields (title, company, source)
2. Deduplicate by (title, company, location)
3. Strip and normalise whitespace in all text fields
"""

import logging
import pandas as pd
from processing.base_processor import BaseProcessor

logger = logging.getLogger(__name__)


class DataCleaner(BaseProcessor):
    """Cleans raw scraped job data."""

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
        text_cols = df.select_dtypes(include="object").columns
        for col in text_cols:
            df[col] = (
                df[col]
                .fillna("")
                .str.strip()
                .str.replace(r"\s+", " ", regex=True)
            )
        return df
