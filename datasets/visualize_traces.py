"""
Trace Visualization Tool

Visualize cache access patterns, Zipf distributions, and temporal patterns.
"""

import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from collections import Counter
from typing import List, Dict, Tuple
import os

# Set style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 8)


def visualize_trace(
    trace: List[int],
    dataset_name: str = "Dataset",
    output_dir: str = "visualizations",
    show: bool = True
):
    """
    Create comprehensive visualization of a trace.

    Args:
        trace: Access trace (list of key IDs)
        dataset_name: Name of dataset for titles
        output_dir: Directory to save plots
        show: Whether to display plots
    """
    os.makedirs(output_dir, exist_ok=True)

    # Create figure with subplots
    fig = plt.figure(figsize=(16, 12))
    fig.suptitle(f'Trace Analysis: {dataset_name}', fontsize=16, fontweight='bold')

    # 1. Frequency Distribution (Zipf)
    ax1 = plt.subplot(2, 3, 1)
    plot_frequency_distribution(trace, ax1)

    # 2. Access Pattern Over Time
    ax2 = plt.subplot(2, 3, 2)
    plot_temporal_pattern(trace, ax2)

    # 3. Unique Keys Over Time
    ax3 = plt.subplot(2, 3, 3)
    plot_unique_keys_over_time(trace, ax3)

    # 4. Inter-arrival Times
    ax4 = plt.subplot(2, 3, 4)
    plot_inter_arrival_times(trace, ax4)

    # 5. Top Keys
    ax5 = plt.subplot(2, 3, 5)
    plot_top_keys(trace, ax5)

    # 6. Reuse Distance
    ax6 = plt.subplot(2, 3, 6)
    plot_reuse_distance(trace, ax6)

    plt.tight_layout()

    # Save
    output_path = os.path.join(output_dir, f'{dataset_name}_analysis.png')
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    print(f"Saved: {output_path}")

    if show:
        plt.show()
    else:
        plt.close()


def plot_frequency_distribution(trace: List[int], ax):
    """Plot frequency distribution (Zipf law)."""
    # Count frequencies
    counter = Counter(trace)
    frequencies = sorted(counter.values(), reverse=True)

    # Plot log-log
    ranks = np.arange(1, len(frequencies) + 1)
    ax.loglog(ranks, frequencies, 'b-', alpha=0.7, linewidth=2)
    ax.scatter(ranks[::max(1, len(ranks)//20)],
               frequencies[::max(1, len(frequencies)//20)],
               color='red', s=30, alpha=0.6, zorder=5)

    # Fit power law
    if len(ranks) > 1:
        coeffs = np.polyfit(np.log(ranks), np.log(frequencies), 1)
        fit_line = np.exp(coeffs[1]) * ranks ** coeffs[0]
        ax.loglog(ranks, fit_line, 'r--', alpha=0.5, linewidth=2,
                 label=f'Power law fit (α≈{-coeffs[0]:.2f})')

    ax.set_xlabel('Rank', fontsize=11)
    ax.set_ylabel('Frequency', fontsize=11)
    ax.set_title('Frequency Distribution (Zipf Law)', fontsize=12, fontweight='bold')
    ax.legend()
    ax.grid(True, alpha=0.3)


def plot_temporal_pattern(trace: List[int], ax):
    """Plot access pattern over time."""
    # Sample for visualization (too many points is slow)
    sample_size = min(5000, len(trace))
    step = max(1, len(trace) // sample_size)
    sampled_trace = trace[::step]
    sampled_time = np.arange(0, len(trace), step)

    ax.scatter(sampled_time, sampled_trace, alpha=0.3, s=1)
    ax.set_xlabel('Time (access index)', fontsize=11)
    ax.set_ylabel('Key ID', fontsize=11)
    ax.set_title('Temporal Access Pattern', fontsize=12, fontweight='bold')
    ax.grid(True, alpha=0.3)


def plot_unique_keys_over_time(trace: List[int], ax):
    """Plot cumulative unique keys over time."""
    unique_keys = []
    seen = set()

    # Sample every N accesses for speed
    sample_interval = max(1, len(trace) // 1000)
    sampled_points = []

    for i, key in enumerate(trace):
        seen.add(key)
        if i % sample_interval == 0:
            sampled_points.append((i, len(seen)))

    times, counts = zip(*sampled_points)
    ax.plot(times, counts, linewidth=2, color='green')
    ax.set_xlabel('Time (access index)', fontsize=11)
    ax.set_ylabel('Cumulative Unique Keys', fontsize=11)
    ax.set_title('Unique Keys Discovery', fontsize=12, fontweight='bold')
    ax.grid(True, alpha=0.3)

    # Add final count
    ax.axhline(y=len(seen), color='red', linestyle='--', alpha=0.5,
               label=f'Total: {len(seen):,}')
    ax.legend()


def plot_inter_arrival_times(trace: List[int], ax):
    """Plot distribution of inter-arrival times for popular keys."""
    # Get top 5 keys
    counter = Counter(trace)
    top_keys = [k for k, v in counter.most_common(5)]

    # Calculate inter-arrival times for each
    all_intervals = []
    for key in top_keys:
        positions = [i for i, k in enumerate(trace) if k == key]
        if len(positions) > 1:
            intervals = np.diff(positions)
            all_intervals.extend(intervals)

    if all_intervals:
        ax.hist(all_intervals, bins=50, alpha=0.7, color='purple', edgecolor='black')
        ax.set_xlabel('Inter-arrival Time', fontsize=11)
        ax.set_ylabel('Count', fontsize=11)
        ax.set_title('Inter-arrival Times (Top Keys)', fontsize=12, fontweight='bold')
        ax.grid(True, alpha=0.3)
        ax.set_yscale('log')


def plot_top_keys(trace: List[int], ax):
    """Plot top 20 most accessed keys."""
    counter = Counter(trace)
    top_20 = counter.most_common(20)
    keys, counts = zip(*top_20)

    colors = plt.cm.viridis(np.linspace(0, 1, len(keys)))
    bars = ax.bar(range(len(keys)), counts, color=colors, edgecolor='black', linewidth=0.5)
    ax.set_xlabel('Key Rank', fontsize=11)
    ax.set_ylabel('Access Count', fontsize=11)
    ax.set_title('Top 20 Most Accessed Keys', fontsize=12, fontweight='bold')
    ax.set_xticks(range(len(keys)))
    ax.set_xticklabels(range(1, len(keys)+1))
    ax.grid(True, alpha=0.3, axis='y')

    # Add percentage
    total = len(trace)
    top_percent = sum(counts) / total * 100
    ax.text(0.95, 0.95, f'Top 20: {top_percent:.1f}% of accesses',
            transform=ax.transAxes, ha='right', va='top',
            bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))


def plot_reuse_distance(trace: List[int], ax):
    """Plot reuse distance distribution."""
    last_access = {}
    reuse_distances = []

    for i, key in enumerate(trace):
        if key in last_access:
            distance = i - last_access[key]
            reuse_distances.append(distance)
        last_access[key] = i

    if reuse_distances:
        # Log scale histogram
        bins = np.logspace(0, np.log10(max(reuse_distances)), 50)
        ax.hist(reuse_distances, bins=bins, alpha=0.7, color='orange', edgecolor='black')
        ax.set_xscale('log')
        ax.set_yscale('log')
        ax.set_xlabel('Reuse Distance', fontsize=11)
        ax.set_ylabel('Count', fontsize=11)
        ax.set_title('Reuse Distance Distribution', fontsize=12, fontweight='bold')
        ax.grid(True, alpha=0.3)


def compare_datasets(
    datasets: Dict[str, List[int]],
    output_dir: str = "visualizations",
    show: bool = True
):
    """
    Compare multiple datasets side by side.

    Args:
        datasets: Dictionary mapping dataset name to trace
        output_dir: Directory to save plots
        show: Whether to display plots
    """
    os.makedirs(output_dir, exist_ok=True)

    fig, axes = plt.subplots(2, 3, figsize=(18, 10))
    fig.suptitle('Dataset Comparison', fontsize=16, fontweight='bold')

    # Calculate statistics for each dataset
    stats = {}
    for name, trace in datasets.items():
        counter = Counter(trace)
        frequencies = sorted(counter.values(), reverse=True)
        stats[name] = {
            'trace': trace,
            'frequencies': frequencies,
            'unique_keys': len(counter),
            'total_accesses': len(trace),
            'top_key_percent': frequencies[0] / len(trace) * 100 if frequencies else 0
        }

    # 1. Frequency distributions
    ax = axes[0, 0]
    for name, stat in stats.items():
        ranks = np.arange(1, len(stat['frequencies']) + 1)
        ax.loglog(ranks, stat['frequencies'], alpha=0.7, linewidth=2, label=name)
    ax.set_xlabel('Rank')
    ax.set_ylabel('Frequency')
    ax.set_title('Frequency Distribution Comparison')
    ax.legend()
    ax.grid(True, alpha=0.3)

    # 2. Unique keys
    ax = axes[0, 1]
    names = list(stats.keys())
    unique_counts = [stats[n]['unique_keys'] for n in names]
    ax.bar(range(len(names)), unique_counts, color='skyblue', edgecolor='black')
    ax.set_xticks(range(len(names)))
    ax.set_xticklabels(names, rotation=45, ha='right')
    ax.set_ylabel('Unique Keys')
    ax.set_title('Unique Keys per Dataset')
    ax.grid(True, alpha=0.3, axis='y')

    # 3. Total accesses
    ax = axes[0, 2]
    total_counts = [stats[n]['total_accesses'] for n in names]
    ax.bar(range(len(names)), total_counts, color='lightcoral', edgecolor='black')
    ax.set_xticks(range(len(names)))
    ax.set_xticklabels(names, rotation=45, ha='right')
    ax.set_ylabel('Total Accesses')
    ax.set_title('Total Accesses per Dataset')
    ax.grid(True, alpha=0.3, axis='y')

    # 4. Top key dominance
    ax = axes[1, 0]
    top_percents = [stats[n]['top_key_percent'] for n in names]
    ax.bar(range(len(names)), top_percents, color='lightgreen', edgecolor='black')
    ax.set_xticks(range(len(names)))
    ax.set_xticklabels(names, rotation=45, ha='right')
    ax.set_ylabel('Percentage (%)')
    ax.set_title('Most Popular Key (% of total accesses)')
    ax.grid(True, alpha=0.3, axis='y')

    # 5. Top 10 keys concentration
    ax = axes[1, 1]
    top10_percents = []
    for name, stat in stats.items():
        top10_sum = sum(stat['frequencies'][:10]) if len(stat['frequencies']) >= 10 else sum(stat['frequencies'])
        top10_percents.append(top10_sum / stat['total_accesses'] * 100)
    ax.bar(range(len(names)), top10_percents, color='plum', edgecolor='black')
    ax.set_xticks(range(len(names)))
    ax.set_xticklabels(names, rotation=45, ha='right')
    ax.set_ylabel('Percentage (%)')
    ax.set_title('Top 10 Keys (% of total accesses)')
    ax.grid(True, alpha=0.3, axis='y')

    # 6. Summary table
    ax = axes[1, 2]
    ax.axis('off')
    table_data = []
    for name in names:
        s = stats[name]
        table_data.append([
            name,
            f"{s['total_accesses']:,}",
            f"{s['unique_keys']:,}",
            f"{s['top_key_percent']:.1f}%"
        ])

    table = ax.table(
        cellText=table_data,
        colLabels=['Dataset', 'Accesses', 'Unique Keys', 'Top Key %'],
        cellLoc='center',
        loc='center',
        bbox=[0, 0, 1, 1]
    )
    table.auto_set_font_size(False)
    table.set_fontsize(9)
    table.scale(1, 2)

    plt.tight_layout()

    # Save
    output_path = os.path.join(output_dir, 'dataset_comparison.png')
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    print(f"Saved: {output_path}")

    if show:
        plt.show()
    else:
        plt.close()


def print_trace_stats(trace: List[int], dataset_name: str = "Dataset"):
    """Print detailed statistics about a trace."""
    counter = Counter(trace)
    frequencies = sorted(counter.values(), reverse=True)

    print(f"\n{'='*60}")
    print(f"Statistics for: {dataset_name}")
    print(f"{'='*60}")
    print(f"Total accesses:        {len(trace):,}")
    print(f"Unique keys:           {len(counter):,}")
    print(f"Cache ratio:           {len(counter)/len(trace)*100:.2f}%")
    print(f"\nMost popular key:      {frequencies[0]:,} accesses ({frequencies[0]/len(trace)*100:.1f}%)")
    print(f"Least popular key:     {frequencies[-1]:,} accesses")
    print(f"Mean accesses per key: {np.mean(frequencies):.1f}")
    print(f"Median accesses:       {np.median(frequencies):.1f}")

    # Top 10 concentration
    top10 = sum(frequencies[:10]) if len(frequencies) >= 10 else sum(frequencies)
    print(f"\nTop 10 keys:           {top10:,} accesses ({top10/len(trace)*100:.1f}%)")

    # Top 100 concentration
    top100 = sum(frequencies[:100]) if len(frequencies) >= 100 else sum(frequencies)
    print(f"Top 100 keys:          {top100:,} accesses ({top100/len(trace)*100:.1f}%)")

    print(f"{'='*60}\n")


if __name__ == "__main__":
    # Example usage
    import sys
    sys.path.insert(0, '..')

    from dataset_loader import load_trace

    print("Loading datasets...")

    # Load LLM datasets
    llm_datasets = {}
    print("here")
    for name in ['online-qa', 'aibrix-synthetic', 'qwen-bailian']:
        print("here 2")
        trace, metadata = load_trace(name, num_accesses=50000)
        # print(f"\n\n\n\n\n\n ******** Loading {name} ********")
        # print("trace", trace)
        # print(f"\n\n\n\n\n\n ******** Loading {name} ********")
        llm_datasets[name] = trace
        print_trace_stats(trace, name)
        visualize_trace(trace, name, output_dir='../visualizations', show=False)

    # Load DLRM datasets
    dlrm_datasets = {}
    for name in ['ad-ctr-user', 'qb-video']:
        trace, metadata = load_trace(name, num_accesses=50000)
        dlrm_datasets[name] = trace
        print_trace_stats(trace, name)
        visualize_trace(trace, name, output_dir='../visualizations', show=False)

    # Compare all datasets
    all_datasets = {**llm_datasets, **dlrm_datasets}
    compare_datasets(all_datasets, output_dir='../visualizations', show=False)

    # Compare LLM vs DLRM
    print("\nCreating LLM comparison...")
    compare_datasets(llm_datasets, output_dir='../visualizations', show=False)

    print("\nCreating DLRM comparison...")
    compare_datasets(dlrm_datasets, output_dir='../visualizations', show=False)

    print("\nAll visualizations saved to ../visualizations/")
