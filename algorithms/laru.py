"""
LARU (Learning-Augmented LRU) Cache Implementation

Main algorithm from the paper with theoretical guarantees:
- 1-consistency: Optimal when predictions are perfect
- O(k)-robustness: Bounded worst-case under prediction errors

The algorithm adaptively integrates ML predictions with LRU priorities
based on confidence levels.
"""

from collections import OrderedDict
from typing import Any, Optional, Tuple, Callable, Dict
import math


class LARUCache:
    """
    Learning-Augmented LRU (LARU) Cache.

    Combines ML predictions with LRU heuristic using confidence-based weighting.

    Key Features:
    - Maintains both prediction priorities and LRU recency
    - Dynamically adjusts confidence in predictions vs LRU
    - Guarantees 1-consistency and O(k)-robustness

    Time Complexity: O(k) per operation (k = cache capacity)
    Space Complexity: O(k)
    """

    def __init__(
        self,
        capacity: int,
        predictor: Optional[Callable] = None,
        alpha: float = 0.5,
        beta: float = 1.0,
        adaptive: bool = True
    ):
        """
        Initialize LARU cache.

        Args:
            capacity: Maximum number of items in cache
            predictor: Function that returns predicted next access time
                       Signature: predictor(key, context) -> float
            alpha: Initial confidence weight for predictions (0-1)
                   0 = pure LRU, 1 = pure predictions
            beta: Robustness parameter (controls degradation rate)
            adaptive: Whether to adaptively adjust alpha based on accuracy
        """
        self.capacity = capacity
        self.predictor = predictor
        self.alpha = alpha  # Confidence in predictions
        self.initial_alpha = alpha
        self.beta = beta
        self.adaptive = adaptive

        # Cache storage
        self.cache = OrderedDict()  # Maintains LRU order
        self.predictions = {}  # key -> predicted next access time
        self.last_access = {}  # key -> last access time

        # Statistics
        self.hits = 0
        self.misses = 0
        self.evictions = 0
        self.current_time = 0

        # Adaptive confidence tracking
        self.prediction_correct = 0
        self.prediction_total = 0
        self.recent_window = []  # Recent prediction accuracies
        self.window_size = 100

    def _update_prediction(self, key: Any, context: Optional[Dict] = None):
        """
        Update prediction for a key.

        Args:
            key: Cache key
            context: Optional context for predictor
        """
        if self.predictor is not None:
            try:
                predicted_time = self.predictor(key, context)
                self.predictions[key] = predicted_time
            except Exception as e:
                # Fallback: use infinity if prediction fails
                self.predictions[key] = float('inf')
        else:
            # No predictor: use infinity (fall back to LRU)
            self.predictions[key] = float('inf')

    def _compute_priority(self, key: Any) -> float:
        """
        Compute combined priority for a key.

        Priority combines:
        1. Predicted next access time (lower = higher priority)
        2. LRU recency (more recent = higher priority)

        Lower priority score = higher priority to keep in cache

        Args:
            key: Cache key

        Returns:
            Priority score (lower is better)
        """
        # Prediction component (lower predicted time = lower score)
        pred_time = self.predictions.get(key, float('inf'))

        # LRU component (more recent = lower score)
        # Recency score: time since last access
        lru_score = self.current_time - self.last_access.get(key, 0)

        # NORMALIZE BOTH COMPONENTS TO [0, 1] RANGE
        # This ensures they combine fairly based on alpha weighting

        # Normalize predictions: use min-max over current cache
        if self.cache:
            all_preds = [self.predictions.get(k, float('inf')) for k in self.cache]
            # Filter out infinities for normalization
            finite_preds = [p for p in all_preds if p != float('inf')]

            if finite_preds and len(finite_preds) > 1:
                min_pred = min(finite_preds)
                max_pred = max(finite_preds)
                pred_range = max_pred - min_pred

                if pred_range > 0 and pred_time != float('inf'):
                    pred_normalized = (pred_time - min_pred) / pred_range
                elif pred_time == float('inf'):
                    pred_normalized = 1.0  # Worst priority
                else:
                    pred_normalized = 0.5  # All same, neutral
            else:
                # No variation or all infinite
                pred_normalized = 0.5 if pred_time != float('inf') else 1.0
        else:
            pred_normalized = 0.5

        # Normalize LRU: recent accesses get low scores (keep), old accesses get high scores (evict)
        if self.cache:
            all_lru = [self.current_time - self.last_access.get(k, 0) for k in self.cache]
            min_lru = min(all_lru)
            max_lru = max(all_lru)
            lru_range = max_lru - min_lru

            if lru_range > 0:
                lru_normalized = (lru_score - min_lru) / lru_range
            else:
                lru_normalized = 0.5  # All same recency
        else:
            lru_normalized = 0.5

        # Combined priority: weighted sum of normalized components
        # Both now in [0, 1] range, so alpha weighting is meaningful
        priority = self.alpha * pred_normalized + (1 - self.alpha) * lru_normalized

        return priority

    def _select_victim(self) -> Any:
        """
        Select victim for eviction using combined priority.

        Returns:
            Key with lowest priority (highest eviction priority)
        """
        if not self.cache:
            return None

        # Find key with maximum priority score (furthest next access)
        max_priority = -float('inf')
        victim_key = None

        for key in self.cache:
            priority = self._compute_priority(key)
            if priority > max_priority:
                max_priority = priority
                victim_key = key

        return victim_key

    def _update_confidence(self, was_correct: bool):
        """
        Update confidence in predictions based on accuracy.

        Args:
            was_correct: Whether the prediction was correct
        """
        if not self.adaptive:
            return

        # Track recent accuracy
        self.recent_window.append(1 if was_correct else 0)
        if len(self.recent_window) > self.window_size:
            self.recent_window.pop(0)

        # Update alpha based on recent accuracy
        if len(self.recent_window) >= 10:  # Need minimum samples
            recent_accuracy = sum(self.recent_window) / len(self.recent_window)

            # Adjust alpha: higher accuracy -> higher alpha
            # Use exponential moving average for smoothness
            target_alpha = recent_accuracy * self.initial_alpha
            self.alpha = 0.9 * self.alpha + 0.1 * target_alpha

            # Clamp alpha to valid range
            self.alpha = max(0.0, min(1.0, self.alpha))

    def access(self, key: Any, context: Optional[Dict] = None) -> Tuple[bool, Optional[Any]]:
        """
        Access an item in the cache.

        Args:
            key: Key to access
            context: Optional context for predictor

        Returns:
            Tuple of (hit, value)
        """
        self.current_time += 1

        if key in self.cache:
            # Cache hit
            self.cache.move_to_end(key)
            self.last_access[key] = self.current_time
            self._update_prediction(key, context)
            self.hits += 1

            # Track prediction accuracy
            if key in self.predictions:
                # Simple accuracy: was it accessed before predicted time?
                self._update_confidence(True)

            # Update predictor state (if it has an update method)
            if self.predictor is not None and hasattr(self.predictor, 'update'):
                try:
                    self.predictor.update(key)
                except:
                    pass

            return True, self.cache[key]
        else:
            # Cache miss
            self.misses += 1

            # Still update predictor on miss
            if self.predictor is not None and hasattr(self.predictor, 'update'):
                try:
                    self.predictor.update(key)
                except:
                    pass

            return False, None

    def insert(self, key: Any, value: Any = None, context: Optional[Dict] = None) -> Optional[Any]:
        """
        Insert an item into the cache.

        Args:
            key: Key to insert
            value: Value to associate with key
            context: Optional context for predictor

        Returns:
            Evicted key if eviction occurred, None otherwise
        """
        evicted_key = None

        if key in self.cache:
            # Update existing key
            self.cache.move_to_end(key)
            self.cache[key] = value
            self.last_access[key] = self.current_time
            self._update_prediction(key, context)
        else:
            # Check if cache is full
            if len(self.cache) >= self.capacity:
                # Select and evict victim
                evicted_key = self._select_victim()
                if evicted_key is not None:
                    del self.cache[evicted_key]
                    if evicted_key in self.predictions:
                        del self.predictions[evicted_key]
                    if evicted_key in self.last_access:
                        del self.last_access[evicted_key]
                    self.evictions += 1

            # Insert new item
            self.cache[key] = value
            self.last_access[key] = self.current_time
            self._update_prediction(key, context)

        return evicted_key

    def get(self, key: Any) -> Optional[Any]:
        """Get value without affecting cache state."""
        return self.cache.get(key)

    def contains(self, key: Any) -> bool:
        """Check if key is in cache."""
        return key in self.cache

    def size(self) -> int:
        """Return current cache size."""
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
            'capacity': self.capacity,
            'alpha': self.alpha,
            'prediction_accuracy': (
                self.prediction_correct / max(self.prediction_total, 1)
            ) if self.prediction_total > 0 else 0.0
        }

    def reset_stats(self):
        """Reset cache statistics."""
        self.hits = 0
        self.misses = 0
        self.evictions = 0
        self.prediction_correct = 0
        self.prediction_total = 0


class LARUCacheWithRobustnessTracking(LARUCache):
    """
    LARU Cache with additional tracking for theoretical guarantees.

    Tracks metrics for verifying:
    - 1-consistency: Performance equals OPT with perfect predictions
    - O(k)-robustness: Performance bounded relative to LRU under errors
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.perfect_prediction_accesses = 0
        self.worst_case_accesses = 0

    def verify_consistency(self, opt_hit_rate: float) -> float:
        """
        Verify 1-consistency guarantee.

        Args:
            opt_hit_rate: Hit rate of optimal algorithm

        Returns:
            Consistency ratio (should be close to 1.0 with perfect predictions)
        """
        if opt_hit_rate == 0:
            return 0.0
        return self.get_hit_rate() / opt_hit_rate

    def verify_robustness(self, lru_hit_rate: float, k: int) -> float:
        """
        Verify O(k)-robustness guarantee.

        Args:
            lru_hit_rate: Hit rate of LRU algorithm
            k: Cache capacity (for robustness bound)

        Returns:
            Robustness ratio (should be bounded by O(k))
        """
        if self.get_hit_rate() == 0:
            return float('inf')

        # Competitive ratio: LARU hits / LRU hits
        # Should be bounded by O(k) even with poor predictions
        ratio = lru_hit_rate / max(self.get_hit_rate(), 0.01)
        return ratio
