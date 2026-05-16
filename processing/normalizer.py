"""
Job Normalizer — Normalises job titles and locations to canonical forms.

Uses mapping files:
    data/mappings/titles.json    — job title variants → canonical titles
    data/mappings/locations.json — location variants → standard city names
"""

import json
import logging
import os
import pandas as pd
from processing.base_processor import BaseProcessor

logger = logging.getLogger(__name__)


class JobNormalizer(BaseProcessor):
    """Normalises job titles and location names."""

    def __init__(self, titles_path: str = None, locations_path: str = None):
        base_dir = os.path.dirname(os.path.dirname(__file__))

        if titles_path is None:
            titles_path = os.path.join(base_dir, "data", "mappings", "titles.json")
        if locations_path is None:
            locations_path = os.path.join(base_dir, "data", "mappings", "locations.json")

        with open(titles_path, encoding="utf-8") as f:
            self._titles = json.load(f)
        with open(locations_path, encoding="utf-8") as f:
            self._locations = json.load(f)

        logger.info(
            f"JobNormalizer loaded: {len(self._titles)} title mappings, "
            f"{len(self._locations)} location mappings"
        )

    def process(self, df: pd.DataFrame) -> pd.DataFrame:
        """Normalise title and location columns."""
        if "title" in df.columns:
            df["title"] = df["title"].apply(self._normalize_title)
        if "location" in df.columns:
            df["location"] = df["location"].apply(self._normalize_location)
        return df

    def _normalize_title(self, title: str) -> str:
        """Map title variants to canonical form. Unknown titles pass through as title-case."""
        if not title:
            return title
        t = title.strip().lower()
        for variant, canonical in self._titles.items():
            if variant.lower() in t:
                return canonical
        return title.strip().title()

    def _normalize_location(self, loc: str) -> str:
        """Map location variants to standard city names."""
        if not loc:
            return loc
        loc = loc.strip()
        return self._locations.get(loc, loc)
