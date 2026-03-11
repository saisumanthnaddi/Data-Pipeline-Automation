"""
Data Pipeline Automation Package
A robust Python data processing pipeline for cleaning, merging, transforming datasets.
"""

__version__ = "1.0.0"
__author__ = "Your Name"
__email__ = "your.email@example.com"

from .pipeline import DataPipeline
from .ingestion import DataIngestion
from .cleaning import DataCleaner
from .transformation import DataTransformer
from .reporting import ReportGenerator
from .utils import load_config, setup_logging

__all__ = [
    'DataPipeline',
    'DataIngestion',
    'DataCleaner',
    'DataTransformer',
    'ReportGenerator',
    'load_config',
    'setup_logging'
]
