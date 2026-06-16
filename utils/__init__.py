"""
Utils Module

Utility functions and classes for cache simulation.
"""

from .cache_simulator import (
    CacheSimulator,
    compare_algorithms,
    compute_hit_rate_by_cache_ratio
)

__all__ = [
    'CacheSimulator',
    'compare_algorithms',
    'compute_hit_rate_by_cache_ratio'
]
