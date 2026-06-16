"""
Cache Simulator

Framework for simulating cache behavior on access traces.
"""

from typing import Any, List, Dict, Tuple, Optional
from collections import defaultdict
import time


class CacheSimulator:
    """
    Simulates cache behavior on an access trace.
    """

    def __init__(self, cache_policy, capacity: int):
        """
        Initialize simulator.

        Args:
            cache_policy: Cache policy instance (LRU, LARU, etc.)
            capacity: Cache capacity
        """
        self.cache = cache_policy
        self.capacity = capacity
        self.results = {}

    def run(
        self,
        access_trace: List[Any],
        verbose: bool = False,
        progress_interval: int = 10000
    ) -> Dict:
        """
        Run simulation on access trace.

        Args:
            access_trace: List of cache accesses
            verbose: Whether to print progress
            progress_interval: Progress update interval

        Returns:
            Dictionary of simulation results and metrics
        """
        start_time = time.time()
        total_accesses = len(access_trace)

        for i, key in enumerate(access_trace):
            # Access cache
            hit, value = self.cache.access(key)

            # Insert on miss
            if not hit:
                self.cache.insert(key, value=key)

            # Progress update
            if verbose and (i + 1) % progress_interval == 0:
                progress = (i + 1) / total_accesses * 100
                print(f"Progress: {progress:.1f}% ({i+1}/{total_accesses})")

        end_time = time.time()
        simulation_time = end_time - start_time

        # Collect results
        stats = self.cache.get_stats()
        results = {
            'hits': stats['hits'],
            'misses': stats['misses'],
            'evictions': stats.get('evictions', 0),
            'hit_rate': stats['hit_rate'],
            'total_accesses': total_accesses,
            'simulation_time': simulation_time,
            'accesses_per_second': total_accesses / max(simulation_time, 0.001)
        }

        # Add algorithm-specific stats
        if 'alpha' in stats:
            results['final_alpha'] = stats['alpha']
        if 'prediction_accuracy' in stats:
            results['prediction_accuracy'] = stats['prediction_accuracy']

        self.results = results
        return results

    def get_results(self) -> Dict:
        """Get simulation results."""
        return self.results


def compare_algorithms(
    access_trace: List[Any],
    capacity: int,
    algorithms: Dict[str, Any],
    verbose: bool = False
) -> Dict[str, Dict]:
    """
    Compare multiple caching algorithms on the same trace.

    Args:
        access_trace: List of cache accesses
        capacity: Cache capacity
        algorithms: Dictionary mapping algorithm name to cache instance
        verbose: Whether to print progress

    Returns:
        Dictionary mapping algorithm name to results
    """
    results = {}

    for name, cache_policy in algorithms.items():
        if verbose:
            print(f"\nRunning {name}...")

        simulator = CacheSimulator(cache_policy, capacity)
        algo_results = simulator.run(access_trace, verbose=verbose)
        results[name] = algo_results

        if verbose:
            print(f"{name} Hit Rate: {algo_results['hit_rate']:.2f}%")

    return results


def compute_hit_rate_by_cache_ratio(
    access_trace: List[Any],
    unique_keys: int,
    cache_ratios: List[float],
    algorithm_factory: callable,
    verbose: bool = False
) -> Dict[float, float]:
    """
    Compute hit rates for different cache ratios.

    Args:
        access_trace: List of cache accesses
        unique_keys: Number of unique keys in trace
        cache_ratios: List of cache ratios (0-1) to test
        algorithm_factory: Function that creates cache instance given capacity
        verbose: Whether to print progress

    Returns:
        Dictionary mapping cache ratio to hit rate
    """
    results = {}

    for ratio in cache_ratios:
        capacity = max(1, int(unique_keys * ratio))

        if verbose:
            print(f"\nCache ratio: {ratio*100:.1f}% (capacity: {capacity})")

        cache = algorithm_factory(capacity)
        simulator = CacheSimulator(cache, capacity)
        sim_results = simulator.run(access_trace, verbose=False)

        results[ratio] = sim_results['hit_rate']

        if verbose:
            print(f"Hit rate: {sim_results['hit_rate']:.2f}%")

    return results
