"""
Base Predictor Interface and Feature Engineering

Defines the interface for cache access predictors and common feature extraction.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
import numpy as np
from collections import deque


class CachePredictor(ABC):
    """
    Abstract base class for cache access predictors.

    Predictors estimate the next access time for cached items.
    """

    @abstractmethod
    def predict(self, key: Any, context: Optional[Dict] = None) -> float:
        """
        Predict the next access time for a key.

        Args:
            key: Cache key
            context: Additional context (access history, features, etc.)

        Returns:
            Predicted next access time (lower = accessed sooner)
        """
        pass

    @abstractmethod
    def update(self, key: Any, actual_next_access: float, context: Optional[Dict] = None):
        """
        Update predictor with observed access.

        Args:
            key: Cache key
            actual_next_access: Actual next access time
            context: Additional context
        """
        pass

    @abstractmethod
    def train(self, training_data: List[Dict]):
        """
        Train the predictor on historical data.

        Args:
            training_data: List of training examples
        """
        pass


class FeatureExtractor:
    """
    Extracts features from cache access patterns for ML predictors.
    """

    def __init__(self, window_size: int = 100):
        """
        Initialize feature extractor.

        Args:
            window_size: Size of history window for features
        """
        self.window_size = window_size
        self.access_history = {}  # key -> deque of access times
        self.frequency_count = {}  # key -> access count
        self.last_access_time = {}  # key -> last access time
        self.current_time = 0

    def update(self, key: Any):
        """
        Update feature state with a new access.

        Args:
            key: Accessed key
        """
        self.current_time += 1

        # Update access history
        if key not in self.access_history:
            self.access_history[key] = deque(maxlen=self.window_size)
            self.frequency_count[key] = 0

        self.access_history[key].append(self.current_time)
        self.frequency_count[key] += 1
        self.last_access_time[key] = self.current_time

    def extract_features(self, key: Any) -> Dict[str, float]:
        """
        Extract features for a given key.

        Features include:
        - Recency: Time since last access
        - Frequency: Total access count
        - Access rate: Recent access frequency
        - Inter-arrival time statistics
        - Temporal patterns

        Args:
            key: Cache key

        Returns:
            Dictionary of features
        """
        features = {}

        if key not in self.access_history or len(self.access_history[key]) == 0:
            # Return default features for unseen keys
            return self._default_features()

        access_times = list(self.access_history[key])

        # 1. Recency: Time since last access
        features['recency'] = self.current_time - self.last_access_time.get(key, 0)

        # 2. Frequency: Total access count
        features['frequency'] = self.frequency_count.get(key, 0)

        # 3. Access rate: Accesses per unit time
        if len(access_times) > 1:
            time_span = access_times[-1] - access_times[0]
            features['access_rate'] = len(access_times) / max(time_span, 1)
        else:
            features['access_rate'] = 0.0

        # 4. Inter-arrival time statistics
        if len(access_times) > 1:
            intervals = np.diff(access_times)
            features['mean_interval'] = np.mean(intervals)
            features['std_interval'] = np.std(intervals)
            features['min_interval'] = np.min(intervals)
            features['max_interval'] = np.max(intervals)
        else:
            features['mean_interval'] = 0.0
            features['std_interval'] = 0.0
            features['min_interval'] = 0.0
            features['max_interval'] = 0.0

        # 5. Recent trend
        if len(access_times) >= 3:
            recent_intervals = np.diff(access_times[-3:])
            features['recent_trend'] = np.mean(recent_intervals)
        else:
            features['recent_trend'] = 0.0

        # 6. Temporal position
        features['time_of_access'] = self.current_time

        # 7. Number of recent accesses
        recent_window = 10
        recent_count = sum(1 for t in access_times if t > self.current_time - recent_window)
        features['recent_access_count'] = recent_count

        return features

    def _default_features(self) -> Dict[str, float]:
        """
        Return default features for unseen keys.

        Returns:
            Dictionary of default feature values
        """
        return {
            'recency': float('inf'),
            'frequency': 0.0,
            'access_rate': 0.0,
            'mean_interval': 0.0,
            'std_interval': 0.0,
            'min_interval': 0.0,
            'max_interval': 0.0,
            'recent_trend': 0.0,
            'time_of_access': self.current_time,
            'recent_access_count': 0.0
        }

    def get_feature_vector(self, key: Any) -> np.ndarray:
        """
        Get feature vector as numpy array.

        Args:
            key: Cache key

        Returns:
            Feature vector
        """
        features = self.extract_features(key)
        # Ensure consistent ordering
        feature_names = sorted(features.keys())
        return np.array([features[name] for name in feature_names])

    def get_feature_names(self) -> List[str]:
        """
        Get ordered list of feature names.

        Returns:
            List of feature names
        """
        dummy_features = self._default_features()
        return sorted(dummy_features.keys())


class SimplePredictor(CachePredictor):
    """
    Simple heuristic predictor based on recency and frequency.

    Uses a weighted combination of:
    - Time since last access (recency)
    - Access frequency
    """

    def __init__(self, recency_weight: float = 0.7):
        """
        Initialize simple predictor.

        Args:
            recency_weight: Weight for recency vs frequency (0-1)
        """
        self.recency_weight = recency_weight
        self.feature_extractor = FeatureExtractor()

    def predict(self, key: Any, context: Optional[Dict] = None) -> float:
        """
        Predict next access time using recency and frequency.

        Args:
            key: Cache key
            context: Optional context

        Returns:
            Predicted next access time
        """
        features = self.feature_extractor.extract_features(key)

        recency = features['recency']
        frequency = features['frequency']

        # Normalize frequency (inverse: higher frequency -> sooner access)
        freq_score = 1.0 / (frequency + 1.0)

        # Combined score (lower = accessed sooner)
        prediction = (
            self.recency_weight * recency +
            (1 - self.recency_weight) * freq_score * 1000
        )

        return prediction

    def update(self, key: Any, actual_next_access: float, context: Optional[Dict] = None):
        """Update feature extractor with new access."""
        self.feature_extractor.update(key)

    def train(self, training_data: List[Dict]):
        """Simple predictor doesn't require training."""
        pass
