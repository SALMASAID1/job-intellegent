"""
Skill Extractor — Uses spaCy EntityRuler to extract technical skills from descriptions.

Entity labels:
    DATA_SKILL — Core data skills (Python, SQL, Spark, etc.)
    TOOL       — Tools and platforms (Docker, Kubernetes, Power BI, etc.)
    ML_SKILL   — Machine learning skills (deep learning, NLP, etc.)

Patterns are loaded from data/skills_patterns.jsonl
"""

import logging
import os
import pandas as pd
from processing.base_processor import BaseProcessor

logger = logging.getLogger(__name__)

# Maximum characters to process per description (performance guard)
MAX_TEXT_LENGTH = 5000


class SkillExtractor(BaseProcessor):
    """Extracts technical skills from job descriptions using spaCy NER."""

    def __init__(self, patterns_path: str = None):
        self._enabled = True
        self._nlp = None

        if patterns_path is None:
            # Default path relative to project root
            patterns_path = os.path.join(
                os.path.dirname(os.path.dirname(__file__)),
                "data", "skills_patterns.jsonl"
            )

        if not os.path.exists(patterns_path):
            logger.warning(
                f"Skill patterns file not found: {patterns_path} — skill extraction disabled"
            )
            self._enabled = False
            return

        try:
            import spacy
        except ImportError:
            logger.warning("spaCy not installed — skill extraction disabled")
            self._enabled = False
            return

        logger.info(f"Loading spaCy model fr_core_news_md...")
        try:
            self._nlp = spacy.load("fr_core_news_md", disable=["parser", "ner"])
        except OSError as e:
            # The EntityRuler patterns used here only require tokenization.
            # Falling back to a blank pipeline keeps extraction working in
            # lightweight environments (e.g., Airflow images without the model).
            logger.warning(
                f"spaCy model fr_core_news_md not found ({e}). "
                "Falling back to spacy.blank('fr') for pattern matching only."
            )
            self._nlp = spacy.blank("fr")

        # Add EntityRuler for pattern-based skill matching
        ruler = self._nlp.add_pipe("entity_ruler")
        ruler.from_disk(patterns_path)
        logger.info(f"Loaded skill patterns from {patterns_path}")

    def process(self, df: pd.DataFrame) -> pd.DataFrame:
        """Extract skills from the 'description' column."""
        if not self._enabled or self._nlp is None:
            df["skills"] = [[] for _ in range(len(df))]
            return df

        if "description" not in df.columns:
            df["skills"] = [[] for _ in range(len(df))]
            return df

        logger.info(f"    Extracting skills from {len(df)} descriptions...")

        df["skills"] = (
            df["description"]
            .fillna("")
            .apply(self._extract)
        )

        # Compute stats
        total_skills = df["skills"].apply(len).sum()
        avg_skills = df["skills"].apply(len).mean()
        logger.info(
            f"    Extracted {total_skills} total skills "
            f"(avg {avg_skills:.1f} per job)"
        )
        return df

    def _extract(self, text: str) -> list:
        """
        Extract unique skill names from text.
        
        Returns:
            Sorted list of unique lowercase skill names
        """
        doc = self._nlp(text[:MAX_TEXT_LENGTH])
        return sorted({ent.text.lower() for ent in doc.ents})
