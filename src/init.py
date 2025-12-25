"""
Educational Analyzer Package.

Пакет для анализа образовательных данных с использованием
методов машинного обучения и статистического анализа.
"""

__version__ = "2.0.0"
__author__ = "Axwell"

from .analyzer import AnalysisResult, EducationalAnalyzer
from .data_loader import DataLoader
from .utils import calculate_statistics, format_report, validate_data

__all__ = [
    "EducationalAnalyzer",
    "AnalysisResult",
    "DataLoader",
    "calculate_statistics",
    "validate_data",
    "format_report",
]
