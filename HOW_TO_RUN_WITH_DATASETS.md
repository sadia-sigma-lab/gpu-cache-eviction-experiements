# How to Run Experiments with Datasets

## 🎯 Quick Start

### Option 1: Run All Paper Experiments (Recommended)

```bash
# Runs all LLM and DLRM workloads from the paper
bash scripts/run_paper_experiments.sh
```

**Time**: ~60-90 minutes  
**Output**: Results for all 5 datasets

---

### Option 2: Run LLM Workloads Only

```bash
# Runs Online-QA, Aibrix-Synthetic, Qwen-Bailian
bash scripts/run_llm_experiments.sh
```

**Time**: ~30-40 minutes  
**Output**: Results in `results/llm_workloads/`

---

### Option 3: Run DLRM Workloads Only

```bash
# Runs AD-CTR-User, QB-video
bash scripts/run_dlrm_experiments.sh
```

**Time**: ~30-40 minutes  
**Output**: Results in `results/dlrm_workloads/`

---

## 📊 Running Individual Datasets

### LLM Workloads

#### Online-QA (Q&A Serving)
```bash
python experiments/run_comparison.py \
    --dataset online-qa \
    --output-dir results/online-qa
```

**Characteristics**:
- High skew (Zipf α=1.5)
- 100K accesses, ~10K unique keys
- Cache ratios: 1%, 2%, 3%
- Expected: ~28% OPT-LRU gap at 1%

#### Aibrix-Synthetic (Synthetic LLM)
```bash
python experiments/run_comparison.py \
    --dataset aibrix-synthetic \
    --output-dir results/aibrix
```

**Characteristics**:
- Very high skew (Zipf α=1.6)
- 100K accesses, ~8K unique keys
- Cache ratios: 1%, 2%, 3%
- Expected: ~25% OPT-LRU gap at 1%

#### Qwen-Bailian (Qwen Model)
```bash
python experiments/run_comparison.py \
    --dataset qwen-bailian \
    --output-dir results/qwen
```

**Characteristics**:
- High skew (Zipf α=1.4)
- 100K accesses, ~12K unique keys
- Cache ratios: 1%, 2%, 3%
- Expected: ~20% OPT-LRU gap at 1%

---

### DLRM Workloads

#### AD-CTR-User (Ad Click Prediction)
```bash
python experiments/run_comparison.py \
    --dataset ad-ctr-user \
    --output-dir results/ad-ctr
```

**Characteristics**:
- Lower skew (Zipf α=0.8)
- 200K accesses, ~20K unique keys
- Cache ratios: 2%, 5%, 10%
- Expected: ~23% OPT-LRU gap at 2%

#### QB-video (Video Recommendation)
```bash
python experiments/run_comparison.py \
    --dataset qb-video \
    --output-dir results/qb-video
```

**Characteristics**:
- Lower skew (Zipf α=0.9)
- 200K accesses, ~25K unique keys
- Cache ratios: 2%, 5%, 10%
- Expected: ~15% OPT-LRU gap at 2%

---

## 🔧 Advanced Options

### Custom Number of Accesses

```bash
# Reduce for faster testing
python experiments/run_comparison.py \
    --dataset online-qa \
    --num-accesses 10000 \
    --output-dir results/test

# Full scale
python experiments/run_comparison.py \
    --dataset online-qa \
    --num-accesses 500000 \
    --output-dir results/large
```

### Custom Cache Ratios

```bash
# Test specific ratios
python experiments/run_comparison.py \
    --dataset online-qa \
    --cache-ratios 0.005 0.01 0.02 \
    --output-dir results/custom

# Single ratio
python experiments/run_comparison.py \
    --dataset ad-ctr-user \
    --cache-ratios 0.05 \
    --output-dir results/single
```

### Use ML Predictor (LightGBM)

```bash
# Better predictions but slower
python experiments/run_comparison.py \
    --dataset online-qa \
    --use-lightgbm \
    --output-dir results/ml_predictor
```

---

## 📁 Output Structure

After running experiments, you'll have:

```
results/
├── llm_workloads/
│   ├── online-qa/
│   │   ├── results.json              # Numerical results
│   │   └── hit_rate_comparison.png   # Visualization
│   ├── aibrix-synthetic/
│   │   ├── results.json
│   │   └── hit_rate_comparison.png
│   └── qwen-bailian/
│       ├── results.json
│       └── hit_rate_comparison.png
└── dlrm_workloads/
    ├── ad-ctr-user/
    │   ├── results.json
    │   └── hit_rate_comparison.png
    └── qb-video/
        ├── results.json
        └── hit_rate_comparison.png
```

---

## 📊 Understanding Results

### View Numerical Results

```bash
cat results/llm_workloads/online-qa/results.json
```

**Example output**:
```json
{
  "LRU": {
    "0.01": 52.3,   // 1% cache: 52.3% hit rate
    "0.02": 65.1,   // 2% cache: 65.1% hit rate
    "0.03": 73.4    // 3% cache: 73.4% hit rate
  },
  "OPT": {
    "0.01": 78.9,   // Optimal: 78.9% hit rate
    "0.02": 85.2,
    "0.03": 88.7
  },
  "LARU": {
    "0.01": 69.5,   // LARU: 69.5% hit rate
    "0.02": 78.3,   // Bridges gap between LRU and OPT
    "0.03": 82.1
  }
}
```

### View Plots

```bash
# On local machine
open results/llm_workloads/online-qa/hit_rate_comparison.png

# On remote server - copy to local
scp user@server:path/results/llm_workloads/*/hit_rate_comparison.png .
```

---

## 🎯 Available Datasets

List all available datasets:

```bash
python << EOF
from datasets.dataset_loader import DatasetLoader
loader = DatasetLoader()
print("Available datasets:")
for dataset in loader.list_available_datasets():
    print(f"  - {dataset}")
EOF
```

**Output**:
```
Available datasets:
  - online-qa
  - aibrix-synthetic
  - qwen-bailian
  - ad-ctr-user
  - qb-video
  - synthetic
```

---

## 🔍 Dataset Information

Get details about a dataset:

```bash
python << EOF
from datasets.dataset_loader import load_trace
trace, metadata = load_trace('online-qa', num_accesses=1000)
print(f"Dataset: {metadata['description']}")
print(f"Type: {metadata['type']}")
print(f"Zipf param: {metadata['zipf_param']}")
print(f"Recommended ratios: {metadata.get('cache_ratios', 'auto')}")
EOF
```

---

## 📈 Comparing Multiple Datasets

Run quick comparison across datasets:

```bash
#!/bin/bash
for dataset in online-qa aibrix-synthetic qwen-bailian ad-ctr-user qb-video; do
    echo "Testing $dataset..."
    python experiments/run_comparison.py \
        --dataset $dataset \
        --num-accesses 10000 \
        --output-dir results/quick/$dataset
done
```

---

## 🚀 Quick Test (Fast)

For rapid testing during development:

```bash
# Small trace, few ratios
python experiments/run_comparison.py \
    --dataset online-qa \
    --num-accesses 5000 \
    --cache-ratios 0.02 0.05 \
    --output-dir results/quick_test
```

**Time**: ~1 minute

---

## 📋 Complete Example Workflow

### Step 1: Setup (First Time)
```bash
bash scripts/setup_environment.sh
conda activate lcr_reproduction
```

### Step 2: Quick Test
```bash
# Verify everything works
python experiments/run_comparison.py \
    --dataset online-qa \
    --num-accesses 5000 \
    --cache-ratios 0.02 \
    --output-dir results/test
```

### Step 3: Run One Dataset
```bash
# Test specific workload
python experiments/run_comparison.py \
    --dataset online-qa \
    --output-dir results/online-qa
```

### Step 4: Run All Datasets
```bash
# Full paper reproduction
bash scripts/run_paper_experiments.sh
```

### Step 5: View Results
```bash
# Check results
ls results/llm_workloads/
cat results/llm_workloads/online-qa/results.json

# Copy plots to view locally
scp -r user@server:path/results/ ./local_results/
```

---

## 🎨 Custom Experiments

### Create Custom Dataset

```python
from datasets.dataset_loader import DatasetLoader

loader = DatasetLoader()

# Generate custom trace
trace = loader._zipf_trace(
    num_accesses=50000,
    num_keys=5000,
    zipf_param=1.3
)

# Save it
metadata = {
    'description': 'My custom workload',
    'type': 'custom',
    'zipf_param': 1.3
}
loader.save_trace(trace, 'my-custom', metadata)

# Use it
# python experiments/run_comparison.py --dataset my-custom
```

### Use Real Trace

If you have a real trace:

```bash
# Format: one key per line
echo "1" > datasets/my-real-trace.txt
echo "5" >> datasets/my-real-trace.txt
echo "2" >> datasets/my-real-trace.txt
# ... your trace data

# Run experiment
python experiments/run_comparison.py \
    --dataset my-real-trace \
    --output-dir results/real_trace
```

---

## 📊 Expected Results

### LLM Workloads (1% cache)
- **OPT-LRU Gap**: 20-28%
- **LARU Improvement**: 10-15% over LRU
- **Gap Closure**: 50-70%

### DLRM Workloads (2% cache)
- **OPT-LRU Gap**: 15-23%
- **LARU Improvement**: 8-12% over LRU
- **Gap Closure**: 40-60%

---

## 🐛 Troubleshooting

### "Dataset not found"
```bash
# List available datasets
python -c "from datasets.dataset_loader import DatasetLoader; print(DatasetLoader().list_available_datasets())"
```

### Slow experiments
```bash
# Reduce trace size
--num-accesses 10000  # Instead of 100000

# Skip ML predictor
# Don't use --use-lightgbm
```

### Out of memory
```bash
# Smaller experiments
python experiments/run_comparison.py \
    --dataset online-qa \
    --num-accesses 5000 \
    --cache-ratios 0.05 \
    --output-dir results/small
```

---

## 📚 See Also

- `datasets/DATASETS_README.md` - Dataset details
- `REPRODUCTION_GUIDE.md` - Complete guide
- `TROUBLESHOOTING.md` - Common issues
- `QUICK_REFERENCE.txt` - Command reference

---

**Ready to reproduce paper results? Start with:**

```bash
bash scripts/run_paper_experiments.sh
```

This will run all experiments and take ~60-90 minutes.
