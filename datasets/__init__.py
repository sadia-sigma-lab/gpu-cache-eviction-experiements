"""
Datasets Module

Provides dataset loaders and utilities for cache access traces.
"""

from .dataset_loader import (
    DatasetLoader,
    load_trace,
    load_llm_trace,
    load_dlrm_trace
)

__all__ = [
    'DatasetLoader',
    'load_trace',
    'load_llm_trace',
    'load_dlrm_trace'
]
