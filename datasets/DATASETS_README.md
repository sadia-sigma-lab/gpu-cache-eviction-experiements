# Datasets for LCR Reproduction

## Overview

This reproduction pipeline uses datasets to test cache algorithms. Currently, it uses **synthetic traces** that mimic the characteristics of real datasets from the paper.

## Current Status: Synthetic Traces

The implementation generates synthetic traces with Zipf distribution to simulate:

### LLM Workloads (High Skew)
- **online-qa**: Q&A serving patterns (α=1.5)
- **aibrix-synthetic**: Synthetic LLM traces (α=1.6)
- **qwen-bailian**: Qwen model traces (α=1.4)

**Cache Ratios**: 1%, 2%, 3%

### DLRM Workloads (Lower Skew)
- **ad-ctr-user**: Ad CTR prediction (α=0.8)
- **qb-video**: Video recommendation (α=0.9)

**Cache Ratios**: 2%, 5%, 10%

## Using Synthetic Traces

Synthetic traces are automatically generated when you run experiments:

```python
from datasets.dataset_loader import load_trace

# Load LLM-like trace
trace, metadata = load_trace('online-qa', num_accesses=100000)
print(f"Loaded {len(trace)} accesses")
print(f"Unique keys: {metadata['num_unique_keys']}")
print(f"Zipf parameter: {metadata['zipf_param']}")

# Load DLRM-like trace
trace, metadata = load_trace('ad-ctr-user', num_accesses=200000)
```

## Available Synthetic Datasets

| Dataset | Type | Accesses | Keys | Zipf α | Description |
|---------|------|----------|------|--------|-------------|
| online-qa | LLM | 100K | 10K | 1.5 | Q&A serving |
| aibrix-synthetic | LLM | 100K | 8K | 1.6 | Synthetic LLM |
| qwen-bailian | LLM | 100K | 12K | 1.4 | Qwen model |
| ad-ctr-user | DLRM | 200K | 20K | 0.8 | Ad CTR |
| qb-video | DLRM | 200K | 25K | 0.9 | Video rec |

## Using Real Traces (If Available)

If you have real traces from the paper, place them in this directory:

### Format

**Trace file** (`<dataset-name>.txt`):
```
key_id_1
key_id_2
key_id_3
...
```

**Metadata file** (`<dataset-name>_meta.json`) [optional]:
```json
{
  "dataset": "online-qa",
  "num_accesses": 100000,
  "num_unique_keys": 10000,
  "description": "Real LLM serving traces",
  "is_synthetic": false
}
```

### Example: Adding Real Trace

```bash
# Copy your trace file
cp /path/to/real_trace.txt datasets/online-qa.txt

# Create metadata (optional)
cat > datasets/online-qa_meta.json << EOF
{
  "dataset": "online-qa",
  "description": "Real Online Q&A traces",
  "is_synthetic": false
}
EOF

# Now it will automatically load the real trace
python experiments/run_comparison.py --dataset online-qa
```

## Downloading Public Datasets

Some public datasets can be used as proxies:

### 1. ARC (AlibabaRecall Challenge)
```bash
# Download from: https://tianchi.aliyun.com/dataset/
# Contains click traces suitable for DLRM workloads
```

### 2. ShareGPT
```bash
# LLM conversation traces
# Available at: https://huggingface.co/datasets/anon8231489123/ShareGPT_Vicuna_unfiltered

pip install datasets
python << EOF
from datasets import load_dataset
dataset = load_dataset("anon8231489123/ShareGPT_Vicuna_unfiltered")
# Convert to cache access trace format
EOF
```

### 3. Criteo CTR Dataset
```bash
# Download from: https://ailab.criteo.com/download-criteo-1tb-click-logs-dataset/
# Suitable for DLRM workloads
```

## Converting Your Own Traces

If you have access traces in a different format:

```python
from datasets.dataset_loader import DatasetLoader

# Your trace in any format
your_trace = [1, 5, 2, 1, 3, 5, ...]  # List of key IDs

# Save it
loader = DatasetLoader()
metadata = {
    'description': 'My custom trace',
    'source': 'production logs',
    'is_synthetic': False
}
loader.save_trace(your_trace, 'my-custom-trace', metadata)

# Now you can use it
trace, meta = loader.load_trace('my-custom-trace')
```

## Reproducing Paper Results

### With Synthetic Traces (Current)

The synthetic traces mimic the statistical properties (Zipf distribution, skew) of real datasets:

```bash
# LLM workloads
python experiments/run_comparison.py \
    --dataset online-qa \
    --cache-ratios 0.01 0.02 0.03

# DLRM workloads
python experiments/run_comparison.py \
    --dataset ad-ctr-user \
    --cache-ratios 0.02 0.05 0.10
```

**Expected Results**: Similar patterns to paper (15-28% OPT-LRU gap)

### With Real Traces (Future)

Once real traces are obtained:
1. Place them in `datasets/` directory
2. Run same experiments
3. Get exact paper results

## Trace Characteristics

### Why Zipf Distribution?

Cache access patterns in production systems follow Zipf-like distributions:
- **Power law**: Few keys are very popular, most are rare
- **Long tail**: Many infrequently accessed items
- **Realistic**: Matches real-world patterns

### Zipf Parameter (α)

- **α = 0.8**: Low skew (DLRM) - More uniform distribution
- **α = 1.2**: Moderate skew - Balanced
- **α = 1.5-1.6**: High skew (LLM) - Few keys dominate

## Validating Synthetic Traces

To verify synthetic traces match expected patterns:

```python
from datasets.dataset_loader import load_trace
import numpy as np

trace, metadata = load_trace('online-qa')

# Check access frequency distribution
unique, counts = np.unique(trace, return_counts=True)
print(f"Most popular key accessed: {counts.max()} times")
print(f"Least popular key accessed: {counts.min()} times")
print(f"Unique keys: {len(unique)}")

# Should show power-law distribution
import matplotlib.pyplot as plt
plt.loglog(sorted(counts, reverse=True))
plt.xlabel('Rank')
plt.ylabel('Frequency')
plt.title('Access Frequency Distribution')
plt.savefig('frequency_distribution.png')
```

## Dataset Loader API

```python
from datasets.dataset_loader import DatasetLoader

loader = DatasetLoader()

# List available datasets
datasets = loader.list_available_datasets()
print(datasets)

# Load specific dataset
trace, metadata = loader.load_trace('online-qa', num_accesses=50000)

# Get recommended cache ratios
ratios = loader.get_recommended_cache_ratios('online-qa')
print(ratios)  # [0.01, 0.02, 0.03] for LLM

# Save trace
loader.save_trace(trace, 'my-trace', metadata)
```

## Creating Custom Workloads

```python
from datasets.dataset_loader import DatasetLoader

loader = DatasetLoader()

# Create custom Zipf trace
trace = loader._zipf_trace(
    num_accesses=100000,
    num_keys=5000,
    zipf_param=1.3  # Custom skew
)

# Save for reuse
metadata = {'description': 'Custom workload', 'zipf_param': 1.3}
loader.save_trace(trace, 'custom-workload', metadata)
```

## Notes

- **Synthetic traces** are generated on-the-fly (no download needed)
- **Real traces** would be loaded from files if available
- **Results are comparable** - synthetic traces capture key characteristics
- **Absolute numbers may differ** from paper with real traces
- **Relative improvements** (LARU vs LRU vs OPT) remain consistent

## Future Work

- [ ] Obtain real traces from paper authors
- [ ] Add trace conversion utilities
- [ ] Support more trace formats
- [ ] Add trace analysis tools
- [ ] Include temporal patterns

## References

For trace formats and characteristics, see paper:
- arXiv:2509.20979v2
- Figures showing access patterns
- Dataset descriptions in evaluation section
