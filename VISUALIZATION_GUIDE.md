# Dataset Trace Visualization Guide

## 🎨 Quick Start

### Generate All Visualizations

```bash
# Generate visualizations for all datasets
bash scripts/visualize_datasets.sh
```

**Output**: Creates visualizations in `visualizations/` directory

**Time**: ~2-3 minutes

---

## 📊 What Gets Visualized

### **Individual Dataset Analysis** (6 plots per dataset)

Each dataset gets a comprehensive analysis showing:

1. **Frequency Distribution (Zipf Law)**
   - Log-log plot showing power-law behavior
   - Fitted curve with estimated α parameter
   - Shows data skewness

2. **Temporal Access Pattern**
   - How keys are accessed over time
   - Shows temporal locality
   - Identifies patterns and clustering

3. **Unique Keys Discovery**
   - Cumulative unique keys over time
   - Shows working set growth
   - Helps determine cache sizing

4. **Inter-arrival Times**
   - Time between accesses to popular keys
   - Shows temporal patterns
   - Indicates predictability

5. **Top 20 Keys**
   - Most frequently accessed keys
   - Concentration of accesses
   - Shows skew level

6. **Reuse Distance Distribution**
   - Distance between re-accesses
   - Log-log distribution
   - Predicts cache performance

---

## 🖼️ Generated Files

After running `bash scripts/visualize_datasets.sh`:

```
visualizations/
├── online-qa_analysis.png          # LLM dataset 1
├── aibrix-synthetic_analysis.png   # LLM dataset 2
├── qwen-bailian_analysis.png       # LLM dataset 3
├── ad-ctr-user_analysis.png        # DLRM dataset 1
├── qb-video_analysis.png           # DLRM dataset 2
└── dataset_comparison.png          # Compare all datasets
```

---

## 🔬 Individual Dataset Visualization

### Visualize Specific Dataset

```python
import sys
sys.path.insert(0, 'datasets')

from visualize_traces import visualize_trace, print_trace_stats
from dataset_loader import load_trace

# Load dataset
trace, metadata = load_trace('online-qa', num_accesses=50000)

# Print statistics
print_trace_stats(trace, 'online-qa')

# Create visualization
visualize_trace(trace, 'online-qa', output_dir='visualizations')
```

**Output Example**:
```
============================================================
Statistics for: online-qa
============================================================
Total accesses:        50,000
Unique keys:           9,847
Cache ratio:           19.69%

Most popular key:      1,234 accesses (2.5%)
Least popular key:     1 accesses
Mean accesses per key: 5.1
Median accesses:       3.0

Top 10 keys:           8,456 accesses (16.9%)
Top 100 keys:          15,234 accesses (30.5%)
============================================================
```

---

## 📈 Comparing Multiple Datasets

### Compare All Datasets

```python
from visualize_traces import compare_datasets
from dataset_loader import load_trace

# Load multiple datasets
datasets = {}
for name in ['online-qa', 'aibrix-synthetic', 'ad-ctr-user']:
    trace, _ = load_trace(name, num_accesses=50000)
    datasets[name] = trace

# Create comparison
compare_datasets(datasets, output_dir='visualizations')
```

**Comparison Includes**:
1. Frequency distributions overlaid
2. Unique keys count
3. Total accesses
4. Top key dominance
5. Top 10 concentration
6. Summary statistics table

---

## 🎯 Understanding the Plots

### **1. Frequency Distribution (Zipf Law)**

```
Log(Frequency)
    │     ╲
    │      ╲
    │       ╲        ← Power law
    │        ╲         (straight line in log-log)
    │         ╲
    │          ╲
    └───────────────> Log(Rank)
```

**What it shows**:
- **Steep slope** (α > 1.5) = High skew (LLM workloads)
- **Gentle slope** (α < 1.0) = Low skew (DLRM workloads)
- **Straight line** = Perfect Zipf distribution

**LLM datasets**: Steep slope (few keys dominate)
**DLRM datasets**: Gentler slope (more uniform)

---

### **2. Temporal Access Pattern**

```
Key ID
    │  . . .  . .    .  . .
    │ .   .  . . .  . .  .
    │. .  .   .   . .   .
    │  .    .  . .  . . .
    └───────────────────────> Time
```

**What it shows**:
- **Vertical bands** = Temporal locality (same keys clustered)
- **Scattered** = Random access
- **Horizontal lines** = Hot keys (frequently repeated)

---

### **3. Unique Keys Over Time**

```
Unique Keys
    │         ╭────────  (plateau = all keys seen)
    │       ╭─╯
    │    ╭──╯
    │  ╭─╯
    │╭─╯
    └───────────────────────> Time
```

**What it shows**:
- **Fast rise** = Large working set
- **Early plateau** = Small working set (good for caching)
- **Slow rise** = Keys introduced gradually

---

### **4. Reuse Distance**

```
Count
    │ ██
    │ ██
    │ █╲
    │ █ ╲
    │ █  ╲___
    └───────────────> Distance (log scale)
```

**What it shows**:
- **Peak at low distance** = Good temporal locality
- **Long tail** = Some keys rarely reused
- **Shape predicts** = Cache hit rate

---

## 🔍 Interpreting Results

### **LLM Workloads (High Skew)**

**Expected characteristics**:
```
✓ Steep Zipf slope (α ≈ 1.4-1.6)
✓ Top 10 keys: 20-30% of accesses
✓ Top 100 keys: 40-60% of accesses
✓ Strong temporal locality
✓ Fast unique key discovery
```

**Cache implications**:
- Small cache (1-3%) can be effective
- Hot keys dominate
- Predictable patterns

---

### **DLRM Workloads (Lower Skew)**

**Expected characteristics**:
```
✓ Gentler Zipf slope (α ≈ 0.8-0.9)
✓ Top 10 keys: 5-15% of accesses
✓ Top 100 keys: 20-35% of accesses
✓ Weaker temporal locality
✓ Slow unique key discovery
```

**Cache implications**:
- Larger cache needed (5-10%)
- More uniform distribution
- Harder to predict

---

## 📊 Example Statistics

### Online-QA (LLM)
```
Total accesses:     100,000
Unique keys:        10,247
Top key:            2,345 accesses (2.3%)
Top 10:             18,234 accesses (18.2%)
Top 100:            42,156 accesses (42.2%)
Zipf α:             ~1.5
```

### AD-CTR-User (DLRM)
```
Total accesses:     200,000
Unique keys:        19,856
Top key:            1,023 accesses (0.5%)
Top 10:             8,456 accesses (4.2%)
Top 100:            28,123 accesses (14.1%)
Zipf α:             ~0.8
```

---

## 🎨 Custom Visualizations

### Visualize Custom Trace

```python
from visualize_traces import visualize_trace

# Your custom trace
my_trace = [1, 5, 2, 1, 3, 5, 1, ...]  # List of key IDs

# Visualize
visualize_trace(my_trace, 'my-custom-trace', output_dir='my_viz')
```

### Compare LLM vs DLRM

```python
from visualize_traces import compare_datasets
from dataset_loader import load_trace

# Load LLM dataset
llm_trace, _ = load_trace('online-qa', 50000)

# Load DLRM dataset
dlrm_trace, _ = load_trace('ad-ctr-user', 50000)

# Compare
compare_datasets({
    'LLM (online-qa)': llm_trace,
    'DLRM (ad-ctr-user)': dlrm_trace
}, output_dir='llm_vs_dlrm')
```

---

## 🖼️ Viewing Visualizations

### On Local Machine

```bash
# Copy from remote server
scp user@server:/path/visualizations/*.png ./

# View
open online-qa_analysis.png
```

### On Remote Server with X11

```bash
# Enable X11 forwarding
ssh -X user@server

# View plots
python -c "import matplotlib.pyplot as plt; plt.imshow(plt.imread('visualizations/online-qa_analysis.png')); plt.show()"
```

### Convert to PDF

```bash
# Convert all PNGs to PDF
convert visualizations/*.png visualizations/all_visualizations.pdf
```

---

## 🔧 Advanced Usage

### Generate with Different Parameters

```python
from dataset_loader import DatasetLoader
from visualize_traces import visualize_trace

loader = DatasetLoader()

# Generate with custom parameters
trace = loader._zipf_trace(
    num_accesses=100000,
    num_keys=10000,
    zipf_param=1.8  # Very high skew
)

visualize_trace(trace, 'custom-high-skew')
```

### Batch Visualization

```bash
#!/bin/bash
# Visualize all datasets with different sizes

for size in 10000 50000 100000; do
    echo "Visualizing with $size accesses..."
    python << EOF
from dataset_loader import load_trace
from visualize_traces import visualize_trace

for dataset in ['online-qa', 'ad-ctr-user']:
    trace, _ = load_trace(dataset, num_accesses=$size)
    visualize_trace(trace, f'{dataset}_{$size}', output_dir='batch_viz', show=False)
EOF
done
```

---

## 📋 Troubleshooting

### "No display" error

```bash
# Use non-interactive backend
export MPLBACKEND=Agg
python datasets/visualize_traces.py
```

### Memory issues

```bash
# Reduce trace size
python << EOF
from dataset_loader import load_trace
from visualize_traces import visualize_trace

trace, _ = load_trace('online-qa', num_accesses=10000)  # Smaller
visualize_trace(trace, 'online-qa-small')
EOF
```

---

## 🎯 Key Takeaways

### What to Look For:

1. **Zipf Distribution**
   - Confirms synthetic traces match expected patterns
   - α parameter indicates skewness

2. **Temporal Patterns**
   - Shows locality (clustering of accesses)
   - Helps predict cache effectiveness

3. **Concentration**
   - Top-K analysis shows cache potential
   - High concentration = small cache effective

4. **Reuse Distance**
   - Predicts cache hit rates
   - Guides cache size selection

---

## 🚀 Quick Commands

```bash
# Generate all visualizations
bash scripts/visualize_datasets.sh

# View results
ls -lh visualizations/

# Copy to local machine
scp user@server:/path/visualizations/*.png ./
```

**See generated plots to understand your datasets visually!** 🎨
