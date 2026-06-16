"""
LRU (Least Recently Used) Cache Implementation

Standard LRU eviction policy - evicts the least recently used item.
Serves as a baseline for comparison with learning-augmented algorithms.
"""

from collections import OrderedDict
from typing import Any, Optional, List, Tuple


class LRUCache:
    """
    Least Recently Used (LRU) Cache implementation.

    Time Complexity:
        - Access: O(1)
        - Eviction: O(1)
    Space Complexity: O(k) where k is cache capacity
    """

    def __init__(self, capacity: int):
        """
        Initialize LRU cache.

        Args:
            capacity: Maximum number of items the cache can hold
        """
        self.capacity = capacity
        self.cache = OrderedDict()
        self.hits = 0
        self.misses = 0
        self.evictions = 0

    def access(self, key: Any) -> Tuple[bool, Optional[Any]]:
        """
        Access an item in the cache.

        Args:
            key: Key to access

        Returns:
            Tuple of (hit, value):
                - hit: True if key was in cache (cache hit)
                - value: Value associated with key if hit, None otherwise
        """
        if key in self.cache:
            # Cache hit - move to end (most recently used)
            self.cache.move_to_end(key)
            self.hits += 1
            return True, self.cache[key]
        else:
            # Cache miss
            self.misses += 1
            return False, None

    def insert(self, key: Any, value: Any = None) -> Optional[Any]:
        """
        Insert an item into the cache.

        Args:
            key: Key to insert
            value: Value to associate with key (default: None)

        Returns:
            Evicted key if eviction occurred, None otherwise
        """
        evicted_key = None

        if key in self.cache:
            # Update existing key
            self.cache.move_to_end(key)
            self.cache[key] = value
        else:
            # Check if cache is full
            if len(self.cache) >= self.capacity:
                # Evict least recently used (first item)
                evicted_key, _ = self.cache.popitem(last=False)
                self.evictions += 1

            # Insert new item
            self.cache[key] = value

        return evicted_key

    def get(self, key: Any) -> Optional[Any]:
        """
        Get value for key without affecting access order.

        Args:
            key: Key to lookup

        Returns:
            Value if key exists, None otherwise
        """
        return self.cache.get(key)

    def contains(self, key: Any) -> bool:
        """Check if key is in cache."""
        return key in self.cache

    def size(self) -> int:
        """Return current number of items in cache."""
        return len(self.cache)

    def clear(self):
        """Clear all items from cache."""
        self.cache.clear()

    def get_hit_rate(self) -> float:
        """
        Calculate cache hit rate.

        Returns:
            Hit rate as a percentage (0-100)
        """
        total = self.hits + self.misses
        if total == 0:
            return 0.0
        return (self.hits / total) * 100

    def get_stats(self) -> dict:
        """
        Get cache statistics.

        Returns:
            Dictionary with cache statistics
        """
        return {
            'hits': self.hits,
            'misses': self.misses,
            'evictions': self.evictions,
            'hit_rate': self.get_hit_rate(),
            'size': self.size(),
            'capacity': self.capacity
        }

    def reset_stats(self):
        """Reset cache statistics."""
        self.hits = 0
        self.misses = 0
        self.evictions = 0


class LRUCacheWithTimestamp(LRUCache):
    """
    LRU Cache with timestamp tracking for evaluation.
    """

    def __init__(self, capacity: int):
        super().__init__(capacity)
        self.current_time = 0
        self.access_times = {}  # key -> last access time

    def access(self, key: Any) -> Tuple[bool, Optional[Any]]:
        """Access with timestamp tracking."""
        self.current_time += 1
        self.access_times[key] = self.current_time
        return super().access(key)

    def insert(self, key: Any, value: Any = None) -> Optional[Any]:
        """Insert with timestamp tracking."""
        self.current_time += 1
        self.access_times[key] = self.current_time
        evicted_key = super().insert(key, value)

        if evicted_key is not None and evicted_key in self.access_times:
            del self.access_times[evicted_key]

        return evicted_key

    def get_recency_order(self) -> List[Any]:
        """
        Get keys in recency order (most recent first).

        Returns:
            List of keys sorted by recency
        """
        return list(self.cache.keys())[::-1]
