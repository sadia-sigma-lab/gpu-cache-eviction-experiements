"""
Models Module

ML predictors for cache access pattern prediction.
"""

from .predictor import CachePredictor, FeatureExtractor, SimplePredictor

__all__ = [
    'CachePredictor',
    'FeatureExtractor',
    'SimplePredictor',
]

# LightGBM predictor is optional (requires lightgbm package)
try:
    from .lightgbm_predictor import LightGBMPredictor, prepare_training_data_from_trace
    __all__.extend(['LightGBMPredictor', 'prepare_training_data_from_trace'])
except ImportError:
    pass
