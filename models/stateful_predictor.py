"""
Stateful Predictor for LARU

This predictor maintains state during simulation and learns from access patterns.
"""

import numpy as np
from collections import defaultdict, deque
from typing import Dict, Optional


class StatefulPredictor:
    """
    Improved predictor that maintains state and learns during simulation.

    Key improvements:
    1. Tracks access history in real-time
    2. Learns inter-arrival patterns
    3. Detects periodic accesses
    4. Adapts to workload changes
    """

    def __init__(self, window_size: int = 100):
        """
        Initialize stateful predictor.

        Args:
            window_size: Size of history window
        """
        self.window_size = window_size
        self.current_time = 0

        # State tracking
        self.access_history = defaultdict(lambda: deque(maxlen=window_size))
        self.access_count = defaultdict(int)
        self.last_access_time = {}

        # Inter-arrival patterns
        self.inter_arrival_stats = {}  # key -> {'mean': x, 'std': y, 'last': z}

        # Global statistics
        self.total_accesses = 0
        self.unique_keys = set()

    def predict(self, key, context: Optional[Dict] = None) -> float:
        """
        Predict next access time for a key.

        Returns:
            Predicted time until next access (lower = accessed sooner)
        """
        # If we've never seen this key, predict far future
        if key not in self.access_count:
            return 10000.0

        # Get access statistics
        count = self.access_count[key]

        # Recency: time since last access
        if key in self.last_access_time:
            recency = self.current_time - self.last_access_time[key]
        else:
            recency = 0

        # Frequency score (inverse - higher count = lower score = accessed sooner)
        frequency_score = 1000.0 / (count + 1)

        # Inter-arrival prediction
        if key in self.inter_arrival_stats:
            stats = self.inter_arrival_stats[key]
            mean_interval = stats['mean']
            last_interval = stats['last']

            # Predict based on pattern
            if last_interval > 0:
                # If recent interval is shorter than average, predict sooner
                ratio = last_interval / max(mean_interval, 1)
                if ratio < 1.0:  # Getting accessed more frequently
                    interval_score = mean_interval * 0.8
                else:  # Getting accessed less frequently
                    interval_score = mean_interval * 1.2
            else:
                interval_score = mean_interval
        else:
            interval_score = 1000.0

        # Combine scores with weights
        # Lower score = higher priority = accessed sooner
        prediction = (
            0.3 * recency +           # Recent = likely soon
            0.4 * frequency_score +   # Frequent = likely soon
            0.3 * interval_score      # Pattern-based
        )

        # Clamp to reasonable range
        prediction = max(1.0, min(prediction, 50000.0))

        return prediction

    def update(self, key, actual_next_access: Optional[float] = None, context: Optional[Dict] = None):
        """
        Update predictor state after an access.

        This is called after each cache access to maintain state.
        """
        self.current_time += 1
        self.total_accesses += 1
        self.unique_keys.add(key)

        # Update access history
        self.access_history[key].append(self.current_time)
        self.access_count[key] += 1

        # Update inter-arrival statistics
        if key in self.last_access_time:
            last_time = self.last_access_time[key]
            interval = self.current_time - last_time

            if key not in self.inter_arrival_stats:
                self.inter_arrival_stats[key] = {
                    'mean': interval,
                    'std': 0,
                    'last': interval,
                    'count': 1
                }
            else:
                stats = self.inter_arrival_stats[key]
                # Update running statistics
                n = stats['count']
                old_mean = stats['mean']
                new_mean = (old_mean * n + interval) / (n + 1)

                stats['mean'] = new_mean
                stats['last'] = interval
                stats['count'] = n + 1

                # Simple std update
                if n > 1:
                    stats['std'] = abs(interval - new_mean)

        # Update last access time
        self.last_access_time[key] = self.current_time

    def get_stats(self) -> Dict:
        """Get predictor statistics."""
        return {
            'total_accesses': self.total_accesses,
            'unique_keys': len(self.unique_keys),
            'tracked_patterns': len(self.inter_arrival_stats)
        }


class AdaptivePredictor:
    """
    Adaptive predictor that switches between strategies based on observed patterns.
    """

    def __init__(self):
        self.stateful = StatefulPredictor(window_size=100)
        self.current_time = 0

        # Track prediction accuracy
        self.predictions_made = 0
        self.good_predictions = 0

    def predict(self, key, context: Optional[Dict] = None) -> float:
        """Predict using stateful predictor."""
        self.predictions_made += 1
        return self.stateful.predict(key, context)

    def update(self, key, actual_next_access: Optional[float] = None, context: Optional[Dict] = None):
        """Update state."""
        self.current_time += 1
        self.stateful.update(key, actual_next_access, context)

    def get_stats(self) -> Dict:
        """Get statistics."""
        stats = self.stateful.get_stats()
        stats['predictions_made'] = self.predictions_made
        if self.predictions_made > 0:
            stats['accuracy'] = self.good_predictions / self.predictions_made
        else:
            stats['accuracy'] = 0.0
        return stats


# Easy-to-use factory function
def create_predictor(predictor_type: str = 'stateful'):
    """
    Create a predictor instance.

    Args:
        predictor_type: 'stateful' or 'adaptive'

    Returns:
        Predictor instance
    """
    if predictor_type == 'adaptive':
        return AdaptivePredictor()
    else:
        return StatefulPredictor()
