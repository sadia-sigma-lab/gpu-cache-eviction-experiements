"""
Test script to verify improved model works
"""

import sys
import os

# Set environment
os.environ['OMP_NUM_THREADS'] = '4'
os.environ['OPENBLAS_NUM_THREADS'] = '4'
os.environ['PYTHONNOUSERSITE'] = '1'

from algorithms.lru import LRUCache
from algorithms.opt import OPTCache
from algorithms.laru import LARUCache
from models.stateful_predictor import StatefulPredictor
from utils.cache_simulator import CacheSimulator
from datasets.dataset_loader import load_trace

print("="*60)
print("Testing Improved LARU Model")
print("="*60)

# Load dataset
print("\n1. Loading dataset...")
trace, metadata = load_trace('online-qa', num_accesses=10000)
print(f"   Loaded {len(trace)} accesses, {len(set(trace))} unique keys")

# Test capacity
capacity = max(1, int(len(set(trace)) * 0.02))  # 2% cache
print(f"\n2. Testing with capacity={capacity} (2%)")

# Create caches
print("\n3. Running simulations...")

# LRU
print("\n   Testing LRU...")
lru = LRUCache(capacity)
lru_sim = CacheSimulator(lru, capacity)
lru_results = lru_sim.run(trace, verbose=False)
print(f"   LRU Hit Rate: {lru_results['hit_rate']:.2f}%")

# OPT
print("\n   Testing OPT...")
opt = OPTCache(capacity, trace)
opt_sim = CacheSimulator(opt, capacity)
opt_results = opt_sim.run(trace, verbose=False)
print(f"   OPT Hit Rate: {opt_results['hit_rate']:.2f}%")

# LARU with improved predictor
print("\n   Testing LARU with StatefulPredictor...")
predictor = StatefulPredictor()

# Create LARU with predictor that updates during simulation
laru = LARUCache(
    capacity,
    predictor=predictor,  # Pass predictor directly, not as lambda
    alpha=0.5,
    adaptive=True
)

# Run simulation with manual update
hits = 0
misses = 0
for key in trace:
    # Access cache
    hit, value = laru.access(key)

    # Update predictor manually
    predictor.update(key)

    if hit:
        hits += 1
    else:
        # Insert on miss
        laru.insert(key, value=key)
        misses += 1

laru_hit_rate = (hits / (hits + misses)) * 100
print(f"   LARU Hit Rate: {laru_hit_rate:.2f}%")

# Results
print("\n" + "="*60)
print("RESULTS")
print("="*60)
print(f"LRU:  {lru_results['hit_rate']:.2f}%")
print(f"LARU: {laru_hit_rate:.2f}%")
print(f"OPT:  {opt_results['hit_rate']:.2f}%")

improvement = laru_hit_rate - lru_results['hit_rate']
gap = opt_results['hit_rate'] - lru_results['hit_rate']
gap_closed = (improvement / gap * 100) if gap > 0 else 0

print(f"\nImprovement: {improvement:+.2f}% over LRU")
print(f"Gap closed: {gap_closed:.1f}% of OPT-LRU gap")

if improvement > 0.5:
    print("\n✓ SUCCESS: LARU outperforms LRU!")
elif improvement > 0:
    print("\n✓ MARGINAL: LARU slightly better than LRU")
else:
    print("\n✗ ISSUE: LARU not outperforming LRU")
    print("   This may indicate predictor needs more tuning")

# Predictor stats
stats = predictor.get_stats()
print(f"\nPredictor stats:")
print(f"  Total accesses: {stats['total_accesses']}")
print(f"  Unique keys tracked: {stats['unique_keys']}")
print(f"  Patterns learned: {stats['tracked_patterns']}")

# LARU stats
laru_stats = laru.get_stats()
if 'alpha' in laru_stats:
    print(f"\nLARU final alpha: {laru_stats['alpha']:.3f}")
    print(f"  (0.0 = pure LRU, 1.0 = pure predictions)")
