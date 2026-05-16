"""
Processing Pipeline — Chains processors sequentially.

Usage:
    pipeline = ProcessingPipeline([
        DataCleaner(),
        SkillExtractor(),
        JobNormalizer(),
    ])
    df_clean = pipeline.run(df_raw)
"""

import logging
import pandas as pd
from typing import List
from processing.base_processor import BaseProcessor

logger = logging.getLogger(__name__)


class ProcessingPipeline:
    """
    Orchestrates a sequence of BaseProcessor instances.
    Each processor receives the DataFrame output of the previous one.
    """

    def __init__(self, processors: List[BaseProcessor]):
        self._processors = processors
        logger.info(
            f"Pipeline initialized with {len(processors)} steps: "
            f"{[repr(p) for p in processors]}"
        )

    def run(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Execute all processors in order.
        
        Args:
            df: Raw input DataFrame
            
        Returns:
            Fully processed DataFrame
        """
        initial_count = len(df)
        logger.info(f"Pipeline starting with {initial_count} rows")

        for step in self._processors:
            logger.info(f"  ▶ Running step: {step}")
            df = step.process(df)
            logger.info(f"    → {len(df)} rows after {step}")

        logger.info(
            f"Pipeline complete: {initial_count} → {len(df)} rows "
            f"({initial_count - len(df)} removed)"
        )
        return df
