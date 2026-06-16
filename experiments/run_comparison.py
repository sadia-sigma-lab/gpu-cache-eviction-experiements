"""
Main Experiment Runner

Compares LRU, OPT, and LARU on LLM and DLRM workloads.
Reproduces results from the paper.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
import matplotlib.pyplot as plt
from typing import List, Dict
import json
import argparse

from algorithms.lru import LRUCache
from algorithms.opt import OPTCache
from algorithms.laru import LARUCache
from models.predictor import SimplePredictor
from models.lightgbm_predictor import LightGBMPredictor, prepare_training_data_from_trace
from models.stateful_predictor import StatefulPredictor, create_predictor
from models.aggressive_predictor import AggressivePredictor, BurstAwarePredictor
from utils.cache_simulator import compare_algorithms, compute_hit_rate_by_cache_ratio
from datasets.dataset_loader import DatasetLoader, load_trace


def generate_synthetic_trace(
    num_accesses: int = 10000,
    num_unique_keys: int = 1000,
    zipf_param: float = 1.2
) -> List[int]:
    """
    Generate synthetic access trace with Zipf distribution.

    Args:
        num_accesses: Total number of accesses
        num_unique_keys: Number of unique keys
        zipf_param: Zipf distribution parameter (higher = more skewed)

    Returns:
        List of key accesses
    """
    # Generate Zipf-distributed accesses
    ranks = np.arange(1, num_unique_keys + 1)
    probabilities = 1.0 / (ranks ** zipf_param)
    probabilities /= probabilities.sum()

    # Sample accesses
    trace = np.random.choice(num_unique_keys, size=num_accesses, p=probabilities)
    return trace.tolist()


def run_single_experiment(
    access_trace: List[int],
    capacity: int,
    use_lightgbm: bool = False
) -> Dict[str, Dict]:
    """
    Run comparison experiment on a single trace.

    Args:
        access_trace: Access trace
        capacity: Cache capacity
        use_lightgbm: Whether to use LightGBM predictor (vs simple)

    Returns:
        Dictionary of results for each algorithm
    """
    print(f"\n{'='*60}")
    print(f"Running experiment with capacity={capacity}, trace_length={len(access_trace)}")
    print(f"{'='*60}")

    # Prepare predictor for LARU
    if use_lightgbm:
        print("\nTraining LightGBM predictor...")
        training_data = prepare_training_data_from_trace(access_trace[:len(access_trace)//2])
        predictor = LightGBMPredictor()
        predictor.train(training_data)
        print("Training complete")
    else:
        predictor = AggressivePredictor()
        print("\nUsing aggressive predictor")

    # Create algorithm instances
    algorithms = {
        'LRU': LRUCache(capacity),
        'OPT': OPTCache(capacity, access_trace),
        'LARU': LARUCache(
            capacity,
            predictor=predictor,  # Pass directly, not as lambda
            alpha=0.6,
            adaptive=True
        )
    }

    # Run comparison
    results = compare_algorithms(
        access_trace,
        capacity,
        algorithms,
        verbose=True
    )

    return results


def run_cache_ratio_sweep(
    access_trace: List[int],
    cache_ratios: List[float],
    use_lightgbm: bool = False
) -> Dict[str, Dict[float, float]]:
    """
    Run experiments across multiple cache ratios.

    Args:
        access_trace: Access trace
        cache_ratios: List of cache ratios to test
        use_lightgbm: Whether to use LightGBM predictor

    Returns:
        Dictionary mapping algorithm name to {ratio: hit_rate}
    """
    unique_keys = len(set(access_trace))
    print(f"\nUnique keys in trace: {unique_keys}")

    # Prepare predictor
    if use_lightgbm:
        print("\nTraining LightGBM predictor...")
        training_data = prepare_training_data_from_trace(access_trace[:len(access_trace)//2])
        predictor = LightGBMPredictor()
        predictor.train(training_data)
    else:
        # Use aggressive predictor (best performance)
        predictor = AggressivePredictor()
        print("\nUsing aggressive predictor (learns patterns during simulation)")

    results = {}

    # Run for each algorithm
    for algo_name in ['LRU', 'OPT', 'LARU']:
        print(f"\n{'-'*40}")
        print(f"Testing {algo_name}")
        print(f"{'-'*40}")

        def create_algo(capacity):
            if algo_name == 'LRU':
                return LRUCache(capacity)
            elif algo_name == 'OPT':
                return OPTCache(capacity, access_trace)
            elif algo_name == 'LARU':
                # Create fresh predictor for each capacity (needed for state tracking)
                fresh_predictor = AggressivePredictor()
                return LARUCache(
                    capacity,
                    predictor=fresh_predictor,  # Pass directly, not as lambda
                    alpha=0.6,
                    adaptive=True
                )

        hit_rates = compute_hit_rate_by_cache_ratio(
            access_trace,
            unique_keys,
            cache_ratios,
            create_algo,
            verbose=True
        )

        results[algo_name] = hit_rates

    return results


def plot_results(results: Dict[str, Dict[float, float]], output_path: str = None):
    """
    Plot hit rate comparison across cache ratios.

    Args:
        results: Dictionary mapping algorithm to {ratio: hit_rate}
        output_path: Path to save plot (optional)
    """
    plt.figure(figsize=(10, 6))

    for algo_name, hit_rates in results.items():
        ratios = sorted(hit_rates.keys())
        rates = [hit_rates[r] for r in ratios]
        plt.plot([r*100 for r in ratios], rates, marker='o', label=algo_name, linewidth=2)

    # Calculate and plot gap
    if 'OPT' in results and 'LRU' in results:
        ratios = sorted(results['OPT'].keys())
        gaps = [results['OPT'][r] - results['LRU'][r] for r in ratios]
        ax2 = plt.twinx()
        ax2.bar([r*100 for r in ratios], gaps, alpha=0.3, color='gray', label='OPT-LRU Gap')
        ax2.set_ylabel('Hit Rate Gap (%)', fontsize=12)
        ax2.legend(loc='upper right')

    plt.xlabel('Cache Ratio (%)', fontsize=12)
    plt.ylabel('Cache Hit Rate (%)', fontsize=12)
    plt.title('Cache Hit Rate Comparison', fontsize=14, fontweight='bold')
    plt.legend(loc='lower right', fontsize=10)
    plt.grid(True, alpha=0.3)
    plt.tight_layout()

    if output_path:
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        print(f"\nPlot saved to {output_path}")

    plt.show()


def main():
    parser = argparse.ArgumentParser(description='Run LCR reproduction experiments')

    # Dataset options
    parser.add_argument('--dataset', type=str, default=None,
                        help='Dataset name (online-qa, aibrix-synthetic, qwen-bailian, ad-ctr-user, qb-video)')
    parser.add_argument('--num-accesses', type=int, default=None,
                        help='Number of accesses (overrides dataset default)')
    parser.add_argument('--num-keys', type=int, default=1000,
                        help='Number of unique keys (only for custom synthetic)')
    parser.add_argument('--zipf-param', type=float, default=1.2,
                        help='Zipf distribution parameter (only for custom synthetic)')

    # Experiment options
    parser.add_argument('--cache-ratios', type=float, nargs='+',
                        default=None,
                        help='Cache ratios to test (auto-selected if not provided)')
    parser.add_argument('--use-lightgbm', action='store_true',
                        help='Use LightGBM predictor instead of simple predictor')
    parser.add_argument('--output-dir', type=str, default='results',
                        help='Output directory for results')

    args = parser.parse_args()

    # Create output directory
    os.makedirs(args.output_dir, exist_ok=True)

    # Load or generate trace
    if args.dataset:
        print(f"Loading dataset: {args.dataset}")
        loader = DatasetLoader()
        trace, metadata = loader.load_trace(args.dataset, args.num_accesses)

        print(f"Dataset: {metadata.get('description', args.dataset)}")
        print(f"Type: {metadata.get('type', 'unknown')}")
        print(f"Loaded {len(trace)} accesses, {len(set(trace))} unique keys")
        if 'zipf_param' in metadata:
            print(f"Zipf parameter: {metadata['zipf_param']}")

        # Auto-select cache ratios if not provided
        if args.cache_ratios is None:
            args.cache_ratios = loader.get_recommended_cache_ratios(args.dataset)
            print(f"Using recommended cache ratios: {[f'{r*100:.0f}%' for r in args.cache_ratios]}")
    else:
        print("Generating custom synthetic trace...")
        num_accesses = args.num_accesses or 10000
        trace = generate_synthetic_trace(
            num_accesses=num_accesses,
            num_unique_keys=args.num_keys,
            zipf_param=args.zipf_param
        )
        print(f"Generated trace with {len(trace)} accesses, {len(set(trace))} unique keys")

        # Default cache ratios if not provided
        if args.cache_ratios is None:
            args.cache_ratios = [0.01, 0.02, 0.03, 0.05, 0.10]

    # Run experiments
    results = run_cache_ratio_sweep(
        trace,
        args.cache_ratios,
        use_lightgbm=args.use_lightgbm
    )

    # Save results
    results_file = os.path.join(args.output_dir, 'results.json')
    with open(results_file, 'w') as f:
        json.dump(results, f, indent=2)
    print(f"\nResults saved to {results_file}")

    # Plot results
    plot_file = os.path.join(args.output_dir, 'hit_rate_comparison.png')
    plot_results(results, output_path=plot_file)

    # Print summary
    print("\n" + "="*60)
    print("SUMMARY")
    print("="*60)
    for algo, hit_rates in results.items():
        print(f"\n{algo}:")
        for ratio, rate in sorted(hit_rates.items()):
            print(f"  {ratio*100:5.1f}%: {rate:6.2f}% hit rate")

    if 'OPT' in results and 'LRU' in results:
        print("\nLRU-OPT Gap:")
        for ratio in sorted(results['OPT'].keys()):
            gap = results['OPT'][ratio] - results['LRU'][ratio]
            print(f"  {ratio*100:5.1f}%: {gap:6.2f}%")


if __name__ == '__main__':
    main()
