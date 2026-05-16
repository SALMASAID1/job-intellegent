"""
Processing package — NLP-based data cleaning, skill extraction, and normalisation.

Components:
    BaseProcessor       — Abstract base class
    ProcessingPipeline  — Sequential processor chain
    DataCleaner         — Dedup + missing value handling
    SkillExtractor      — spaCy EntityRuler NER
    JobNormalizer       — Title + location canonicalisation
"""

from processing.base_processor import BaseProcessor
from processing.pipeline import ProcessingPipeline
from processing.cleaner import DataCleaner
from processing.skill_extractor import SkillExtractor
from processing.salary_parser import SalaryParser
from processing.normalizer import JobNormalizer

__all__ = [
    "BaseProcessor",
    "ProcessingPipeline",
    "DataCleaner",
    "SkillExtractor",
    "SalaryParser",
    "JobNormalizer",
]
