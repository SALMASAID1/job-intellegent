"""
Base Processor — Abstract base class for all data processing steps.

Part of the composable ProcessingPipeline:
    ProcessingPipeline([DataCleaner(), SkillExtractor(), JobNormalizer()])

Each processor takes a DataFrame and returns a transformed DataFrame.
"""

from abc import ABC, abstractmethod
import pandas as pd


class BaseProcessor(ABC):
    """Abstract base for all data processing steps."""

    @abstractmethod
    def process(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Transform the dataframe and return the result.
        
        Args:
            df: Input DataFrame with job data
            
        Returns:
            Transformed DataFrame
        """
        ...

    def __repr__(self) -> str:
        return self.__class__.__name__
