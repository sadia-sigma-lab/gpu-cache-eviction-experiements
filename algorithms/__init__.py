"""
Cache Algorithms Module

Implements various caching algorithms including:
- LRU (Least Recently Used)
- OPT (Offline Optimal)
- LARU (Learning-Augmented LRU)
- FPB (Follow Prediction Blindly)
- HF (Heuristic-Filtered)
"""

from .lru import LRUCache, LRUCacheWithTimestamp
from .opt import OPTCache, compute_optimal_hit_rate

__all__ = [
    'LRUCache',
    'LRUCacheWithTimestamp',
    'OPTCache',
    'compute_optimal_hit_rate',
]
