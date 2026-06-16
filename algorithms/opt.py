"""
OPT (Offline Optimal) Cache Implementation

Belady's optimal algorithm - evicts the item that will be accessed furthest in the future.
Requires full knowledge of future accesses (offline algorithm).
Used as an upper bound for comparison.
"""

import heapq
from typing import Any, Optional, List, Tuple, Dict
from collections import defaultdict


class OPTCache:
    """
    Offline Optimal (OPT/Belady's) Cache implementation.

    This algorithm has perfect knowledge of future accesses and always
    evicts the item that will be used furthest in the future.

    Time Complexity:
        - Preprocess: O(n) where n is number of accesses
        - Access: O(log k) where k is cache capacity
    Space Complexity: O(n + k)
    """

    def __init__(self, capacity: int, access_sequence: List[Any]):
        """
        Initialize OPT cache with full access sequence.

        Args:
            capacity: Maximum number of items the cache can hold
            access_sequence: Complete sequence of future accesses
        """
        self.capacity = capacity
        self.cache = {}  # key -> value
        self.access_sequence = access_sequence
        self.current_index = 0

        # Preprocess: Build next access map
        self.next_access = self._build_next_access_map()

        # Statistics
        self.hits = 0
        self.misses = 0
        self.evictions = 0

    def _build_next_access_map(self) -> Dict[Any, List[int]]:
        """
        Build map of next access indices for each key.

        Returns:
            Dictionary mapping key to list of future access indices
        """
        next_access_map = defaultdict(list)

        for idx, key in enumerate(self.access_sequence):
            next_access_map[key].append(idx)

        # Reverse lists for efficient popping
        for key in next_access_map:
            next_access_map[key].reverse()

        return next_access_map

    def _get_next_access_time(self, key: Any) -> int:
        """
        Get the next access time for a key.

        Args:
            key: Cache key

        Returns:
            Index of next access, or infinity if no more accesses
        """
        if key not in self.next_access or len(self.next_access[key]) == 0:
            return float('inf')

        # Remove past accesses
        while (self.next_access[key] and
               self.next_access[key][-1] <= self.current_index):
            self.next_access[key].pop()

        if not self.next_access[key]:
            return float('inf')

        return self.next_access[key][-1]

    def access(self, key: Any) -> Tuple[bool, Optional[Any]]:
        """
        Access an item in the cache.

        Args:
            key: Key to access

        Returns:
            Tuple of (hit, value)
        """
        if key in self.cache:
            self.hits += 1
            hit = True
            value = self.cache[key]
        else:
            self.misses += 1
            hit = False
            value = None

        self.current_index += 1
        return hit, value

    def insert(self, key: Any, value: Any = None) -> Optional[Any]:
        """
        Insert an item into the cache using optimal eviction.

        Args:
            key: Key to insert
            value: Value to associate with key

        Returns:
            Evicted key if eviction occurred, None otherwise
        """
        evicted_key = None

        if key in self.cache:
            # Update existing key
            self.cache[key] = value
        else:
            # Check if cache is full
            if len(self.cache) >= self.capacity:
                # Evict item with furthest next access
                evicted_key = self._evict_optimal()
                self.evictions += 1

            # Insert new item
            self.cache[key] = value

        return evicted_key

    def _evict_optimal(self) -> Any:
        """
        Evict the item that will be accessed furthest in the future.

        Returns:
            Key of evicted item
        """
        max_next_access = -1
        victim_key = None

        for key in self.cache:
            next_access = self._get_next_access_time(key)
            if next_access > max_next_access:
                max_next_access = next_access
                victim_key = key

        if victim_key is not None:
            del self.cache[victim_key]

        return victim_key

    def get(self, key: Any) -> Optional[Any]:
        """Get value for key without affecting statistics."""
        return self.cache.get(key)

    def contains(self, key: Any) -> bool:
        """Check if key is in cache."""
        return key in self.cache

    def size(self) -> int:
        """Return current number of items in cache."""
        return len(self.cache)

    def get_hit_rate(self) -> float:
        """Calculate cache hit rate."""
        total = self.hits + self.misses
        if total == 0:
            return 0.0
        return (self.hits / total) * 100

    def get_stats(self) -> dict:
        """Get cache statistics."""
        return {
            'hits': self.hits,
            'misses': self.misses,
            'evictions': self.evictions,
            'hit_rate': self.get_hit_rate(),
            'size': self.size(),
            'capacity': self.capacity
        }


def compute_optimal_hit_rate(access_sequence: List[Any], capacity: int) -> float:
    """
    Compute optimal cache hit rate for a given access sequence.

    Args:
        access_sequence: Sequence of cache accesses
        capacity: Cache capacity

    Returns:
        Optimal hit rate as percentage (0-100)
    """
    cache = OPTCache(capacity, access_sequence)

    for key in access_sequence:
        hit, _ = cache.access(key)
        if not hit:
            cache.insert(key, value=key)

    return cache.get_hit_rate()
