"""
DERIVA - Semantic Drift System

Break algorithmic filter bubbles through controlled epistemic expansion.
"""

__version__ = "0.1.0"
__author__ = "Deriva Project"
__license__ = "MIT"

from deriva.core.semantic_drift import SemanticDriftEngine
from deriva.core.query_generator import QueryGenerator
from deriva.injectors.youtube import YouTubeInjector

__all__ = [
    "SemanticDriftEngine",
    "QueryGenerator",
    "YouTubeInjector",
]
