"""
Aggressive Predictor - Makes bolder predictions than LRU

Key difference: Uses forward-looking predictions based on access acceleration,
not just backward-looking recency/frequency like LRU.
"""

import numpy as np
from collections import defaultdict, deque
from typing import Dict, Optional


class AggressivePredictor:
    """
    Predictor that makes bolder, more differentiated predictions than LRU.

    Key strategies:
    1. Detects access acceleration (getting more popular)
    2. Predicts bursts (clustered accesses)
    3. Penalizes one-time accesses heavily
    4. Rewards consistent patterns
    """

    def __init__(self, window_size: int = 50):
        self.window_size = window_size
        self.current_time = 0

        # State
        self.access_history = defaultdict(lambda: deque(maxlen=window_size))
        self.access_count = defaultdict(int)
        self.last_access_time = {}

        # Acceleration tracking (is this key getting MORE popular?)
        self.recent_interval = {}  # Recent average interval
        self.old_interval = {}     # Older average interval

        self.total_accesses = 0
        self.unique_keys = set()

    def __call__(self, key, context: Optional[Dict] = None) -> float:
        """Make predictor callable for LARU compatibility."""
        return self.predict(key, context)

    def predict(self, key, context: Optional[Dict] = None) -> float:
        """
        Predict next access time.

        Lower score = accessed sooner = keep in cache
        """
        # Unknown key - predict FAR future
        if key not in self.access_count:
            return 100000.0

        count = self.access_count[key]

        # ONE-TIME ACCESS PENALTY
        # If accessed only once, assume it won't be accessed again
        if count == 1:
            return 50000.0  # Very high = evict soon

        # Get recency
        if key in self.last_access_time:
            recency = self.current_time - self.last_access_time[key]
        else:
            recency = 10000

        # FREQUENCY SCORE
        # Use log to compress range
        freq_score = 10000.0 / (1 + np.log1p(count))

        # ACCELERATION DETECTION
        # Is this key being accessed MORE frequently over time?
        acceleration_bonus = 1.0

        if len(self.access_history[key]) >= 6:
            times = list(self.access_history[key])

            # Compare recent vs older intervals
            if len(times) >= 6:
                # Recent intervals (last 3 accesses)
                recent = times[-3:]
                recent_intervals = np.diff(recent) if len(recent) > 1 else [1000]
                recent_avg = np.mean(recent_intervals)

                # Older intervals
                old = times[-6:-3]
                old_intervals = np.diff(old) if len(old) > 1 else [1000]
                old_avg = np.mean(old_intervals)

                # If intervals are DECREASING, key is accelerating (more popular)
                if old_avg > 0:
                    ratio = recent_avg / old_avg

                    if ratio < 0.8:  # Getting accessed faster
                        acceleration_bonus = 0.5  # Strong boost (lower score = keep)
                    elif ratio > 1.5:  # Slowing down
                        acceleration_bonus = 2.0  # Penalty (higher score = evict)

        # BURST DETECTION
        # Are accesses clustered together?
        burst_bonus = 1.0
        if len(self.access_history[key]) >= 3:
            times = list(self.access_history[key])
            recent_3 = times[-3:]

            # Check if all 3 recent accesses were close together
            if len(recent_3) == 3:
                span = recent_3[-1] - recent_3[0]
                if span < 100:  # Very clustered
                    burst_bonus = 0.7  # Likely to continue

        # COMBINE SCORES
        # Weight toward patterns, not just recency
        base_score = (
            0.2 * recency +      # Less weight on recency than LRU
            0.3 * freq_score +   # Moderate frequency weight
            0.5 * recency * acceleration_bonus * burst_bonus  # PATTERN WEIGHT
        )

        # Clamp
        prediction = max(1.0, min(base_score, 100000.0))

        return prediction

    def update(self, key, actual_next_access: Optional[float] = None, context: Optional[Dict] = None):
        """Update state after access."""
        self.current_time += 1
        self.total_accesses += 1
        self.unique_keys.add(key)

        # Track
        self.access_history[key].append(self.current_time)
        self.access_count[key] += 1
        self.last_access_time[key] = self.current_time

    def get_stats(self) -> Dict:
        """Get stats."""
        return {
            'total_accesses': self.total_accesses,
            'unique_keys': len(self.unique_keys),
            'tracked_patterns': len([k for k, v in self.access_count.items() if v > 1])
        }


class BurstAwarePredictor:
    """
    Even more aggressive - focuses on burst detection.
    """

    def __init__(self):
        self.current_time = 0
        self.access_history = defaultdict(lambda: deque(maxlen=20))
        self.access_count = defaultdict(int)
        self.last_access_time = {}

    def __call__(self, key, context: Optional[Dict] = None) -> float:
        """Make predictor callable for LARU compatibility."""
        return self.predict(key, context)

    def predict(self, key, context: Optional[Dict] = None) -> float:
        """Predict based on burst likelihood."""

        if key not in self.access_count:
            return 100000.0

        count = self.access_count[key]

        # Single access = probably won't see again
        if count == 1:
            return 80000.0

        # Check if currently in a burst
        if key in self.last_access_time:
            time_since = self.current_time - self.last_access_time[key]

            # Very recent access = likely burst
            if time_since < 10:
                return 100.0  # Keep it!
            elif time_since < 50:
                return 500.0
            elif time_since < 200:
                return 2000.0
            else:
                # Long time since access
                # Check historical pattern
                if count > 10:
                    return 5000.0  # Popular overall
                else:
                    return 20000.0  # Not in burst, not popular

        return 10000.0

    def update(self, key, actual_next_access: Optional[float] = None, context: Optional[Dict] = None):
        """Update."""
        self.current_time += 1
        self.access_history[key].append(self.current_time)
        self.access_count[key] += 1
        self.last_access_time[key] = self.current_time

    def get_stats(self) -> Dict:
        return {
            'total_accesses': self.current_time,
            'unique_keys': len(set(self.access_count.keys())),
            'tracked_patterns': len([k for k, v in self.access_count.items() if v > 1])
        }


def create_aggressive_predictor(predictor_type: str = 'aggressive'):
    """
    Factory function.

    Args:
        predictor_type: 'aggressive' or 'burst'
    """
    if predictor_type == 'burst':
        return BurstAwarePredictor()
    else:
        return AggressivePredictor()
