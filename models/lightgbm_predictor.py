"""
LightGBM-based Cache Predictor

Uses gradient boosting to predict next access times based on
extracted features from access patterns.
"""

import numpy as np
from typing import Any, Dict, List, Optional
import pickle

try:
    import lightgbm as lgb
    LIGHTGBM_AVAILABLE = True
except ImportError:
    LIGHTGBM_AVAILABLE = False
    print("Warning: LightGBM not available. Install with: pip install lightgbm")

from .predictor import CachePredictor, FeatureExtractor


class LightGBMPredictor(CachePredictor):
    """
    LightGBM-based predictor for cache access times.

    Trains a gradient boosting model to predict the time until
    next access based on historical access patterns.
    """

    def __init__(
        self,
        feature_extractor: Optional[FeatureExtractor] = None,
        n_estimators: int = 100,
        learning_rate: float = 0.1,
        max_depth: int = 6,
        num_leaves: int = 31
    ):
        """
        Initialize LightGBM predictor.

        Args:
            feature_extractor: Feature extractor instance
            n_estimators: Number of boosting iterations
            learning_rate: Learning rate
            max_depth: Maximum tree depth
            num_leaves: Maximum number of leaves
        """
        if not LIGHTGBM_AVAILABLE:
            raise ImportError("LightGBM is required for this predictor")

        self.feature_extractor = feature_extractor or FeatureExtractor()
        self.model = None
        self.is_trained = False

        # Model parameters
        self.params = {
            'objective': 'regression',
            'metric': 'rmse',
            'boosting_type': 'gbdt',
            'n_estimators': n_estimators,
            'learning_rate': learning_rate,
            'max_depth': max_depth,
            'num_leaves': num_leaves,
            'verbose': -1
        }

    def predict(self, key: Any, context: Optional[Dict] = None) -> float:
        """
        Predict next access time for a key.

        Args:
            key: Cache key
            context: Optional context

        Returns:
            Predicted time until next access
        """
        if not self.is_trained or self.model is None:
            # Fallback to simple heuristic if not trained
            features = self.feature_extractor.extract_features(key)
            return features['recency']

        # Extract features and predict
        feature_vector = self.feature_extractor.get_feature_vector(key)
        feature_vector = feature_vector.reshape(1, -1)

        try:
            prediction = self.model.predict(feature_vector)[0]
            # Ensure non-negative prediction
            prediction = max(0, prediction)
            return prediction
        except Exception as e:
            # Fallback on error
            features = self.feature_extractor.extract_features(key)
            return features['recency']

    def update(self, key: Any, actual_next_access: float, context: Optional[Dict] = None):
        """
        Update feature extractor with observed access.

        Args:
            key: Cache key
            actual_next_access: Actual time to next access
            context: Optional context
        """
        self.feature_extractor.update(key)

    def train(self, training_data: List[Dict]):
        """
        Train the LightGBM model on historical access data.

        Args:
            training_data: List of training examples, each with:
                - 'key': cache key
                - 'features': feature dictionary
                - 'next_access_time': time until next access
        """
        if not training_data:
            print("Warning: No training data provided")
            return

        # Prepare training data
        X_train = []
        y_train = []

        for example in training_data:
            if 'features' in example and 'next_access_time' in example:
                # Use provided features
                feature_dict = example['features']
                feature_names = sorted(feature_dict.keys())
                feature_vector = np.array([feature_dict[name] for name in feature_names])
            elif 'key' in example:
                # Extract features from key
                key = example['key']
                feature_vector = self.feature_extractor.get_feature_vector(key)
            else:
                continue

            X_train.append(feature_vector)
            y_train.append(example['next_access_time'])

        if not X_train:
            print("Warning: No valid training examples")
            return

        X_train = np.array(X_train)
        y_train = np.array(y_train)

        # Train model
        print(f"Training LightGBM on {len(X_train)} examples...")
        train_data = lgb.Dataset(X_train, label=y_train)

        self.model = lgb.train(
            self.params,
            train_data,
            num_boost_round=self.params['n_estimators']
        )

        self.is_trained = True
        print("Training complete")

    def save(self, filepath: str):
        """
        Save model to disk.

        Args:
            filepath: Path to save model
        """
        if self.model is None:
            print("Warning: No model to save")
            return

        with open(filepath, 'wb') as f:
            pickle.dump({
                'model': self.model,
                'params': self.params,
                'feature_extractor': self.feature_extractor
            }, f)

    def load(self, filepath: str):
        """
        Load model from disk.

        Args:
            filepath: Path to load model from
        """
        with open(filepath, 'rb') as f:
            data = pickle.load(f)
            self.model = data['model']
            self.params = data['params']
            self.feature_extractor = data['feature_extractor']
            self.is_trained = True

    def get_feature_importance(self) -> Dict[str, float]:
        """
        Get feature importance scores.

        Returns:
            Dictionary mapping feature names to importance scores
        """
        if not self.is_trained or self.model is None:
            return {}

        feature_names = self.feature_extractor.get_feature_names()
        importance_scores = self.model.feature_importance(importance_type='gain')

        return dict(zip(feature_names, importance_scores))


def prepare_training_data_from_trace(access_trace: List[Any]) -> List[Dict]:
    """
    Prepare training data from an access trace.

    Args:
        access_trace: List of accessed keys in order

    Returns:
        List of training examples with features and labels
    """
    feature_extractor = FeatureExtractor()
    training_data = []

    # Build next access map
    next_access = {}
    for i in range(len(access_trace) - 1, -1, -1):
        key = access_trace[i]
        if key not in next_access:
            next_access[key] = []
        next_access[key].append(i)

    # Reverse to get chronological order
    for key in next_access:
        next_access[key].reverse()

    # Extract features and labels
    for i, key in enumerate(access_trace):
        # Update feature extractor
        feature_extractor.update(key)

        # Get features at this point
        features = feature_extractor.extract_features(key)

        # Find next access time
        key_accesses = next_access.get(key, [])
        # Remove current and past accesses
        future_accesses = [t for t in key_accesses if t > i]

        if future_accesses:
            next_time = future_accesses[0]
            time_to_next = next_time - i
        else:
            # No future access - use large value
            time_to_next = len(access_trace) - i + 1000

        training_data.append({
            'key': key,
            'features': features,
            'next_access_time': time_to_next,
            'current_time': i
        })

    return training_data
