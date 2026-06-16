# Where Datasets Are Stored

## 📁 Storage Location

### **Default Location**
```
/proj/benchmarking/podal/asifs/KV cache/lcr_reproduction/datasets/
```

This is the `datasets/` directory inside the project folder.

---

## 🎯 How Datasets Work

### **Current Status: Synthetic Generation (NO Storage Needed)**

**The datasets are NOT pre-stored!** They are **generated on-the-fly** when you run experiments.

Here's what happens:

```python
# When you run:
python experiments/run_comparison.py --dataset online-qa

# The code:
1. Checks: Does datasets/online-qa.txt exist?
   → NO (file doesn't exist)

2. Generates synthetic trace with Zipf distribution
   → Creates access pattern in memory
   → Uses parameters: Zipf α=1.5, 10K keys, 100K accesses

3. Runs experiment with this trace
   → Never saves to disk (unless you tell it to)
```

---

## 📊 What's Actually in the `datasets/` Directory

```
datasets/
├── __init__.py              # Python module file
├── dataset_loader.py        # Dataset loader code
├── DATASETS_README.md       # Documentation
└── __pycache__/             # Python cache (auto-generated)
```

**No actual dataset files!** Everything is generated in memory.

---

## 💾 Where Data Would Be Stored (If You Save It)

If you explicitly save a dataset, it goes here:

### **Saved Dataset Files**
```
datasets/
├── <dataset-name>.txt       # Trace file (one key per line)
└── <dataset-name>_meta.json # Metadata (optional)
```

### **Example: Saving a Dataset**

```python
from datasets.dataset_loader import DatasetLoader

loader = DatasetLoader()

# Generate trace
trace, metadata = loader.load_trace('online-qa', num_accesses=100000)

# Save for reuse
loader.save_trace(trace, 'online-qa', metadata)
```

**After saving:**
```
datasets/
├── online-qa.txt            # 100K lines of key IDs
└── online-qa_meta.json      # Metadata about the trace
```

---

## 🔄 Data Flow Diagram

```
User runs experiment
       ↓
  Does dataset file exist?
       ↓
    NO ────→ Generate synthetic trace in memory
       ↓            ↓
       ↓      (Zipf distribution)
       ↓            ↓
       ↓      Pass to experiment
       ↓            ↓
       ↓      Run algorithms (LRU, OPT, LARU)
       ↓            ↓
       └──→  Save RESULTS (not dataset)
                    ↓
              results/<output-dir>/
                ├── results.json
                └── hit_rate_comparison.png
```

---

## 📈 Results Storage (What Actually Gets Saved)

When you run experiments, **results** are saved (not datasets):

```
results/
├── test/
│   ├── results.json              # Hit rates, metrics
│   └── hit_rate_comparison.png   # Visualization
├── llm_workloads/
│   ├── online-qa/
│   │   ├── results.json
│   │   └── hit_rate_comparison.png
│   └── aibrix-synthetic/
│       ├── results.json
│       └── hit_rate_comparison.png
└── dlrm_workloads/
    └── ad-ctr-user/
        ├── results.json
        └── hit_rate_comparison.png
```

---

## 🎨 Why Not Store Datasets?

### **Advantages of On-the-Fly Generation:**

1. ✅ **No download needed** - Works immediately
2. ✅ **No storage space** - Doesn't fill disk
3. ✅ **Reproducible** - Same parameters = same distribution
4. ✅ **Flexible** - Easy to adjust parameters
5. ✅ **Fast** - Zipf generation is quick

### **When You Would Store Datasets:**

Only if you have **real traces** from production:

```bash
# Example: You have real LLM serving logs
# Convert to format and save:

# Format: one key per line
1234
5678
1234
9012
...

# Save as:
cp my_real_trace.txt datasets/online-qa.txt

# Now it will use real data instead of synthetic
```

---

## 🔍 Check What's Stored

### **View Dataset Directory**
```bash
ls -la datasets/
```

**Current output:**
```
datasets/
├── __init__.py
├── dataset_loader.py
├── DATASETS_README.md
└── __pycache__/
```

No `.txt` or `.json` dataset files = all synthetic!

### **Check Results Directory**
```bash
ls -la results/
```

This is where experiment outputs are saved.

---

## 📝 Dataset File Format (If You Save One)

### **Trace File** (`<name>.txt`)
```
1234
5678
1234
9012
1234
3456
...
```
One key ID per line, in access order.

### **Metadata File** (`<name>_meta.json`)
```json
{
  "dataset": "online-qa",
  "description": "Real LLM Q&A serving traces",
  "num_accesses": 100000,
  "num_unique_keys": 10000,
  "zipf_param": 1.5,
  "type": "llm",
  "is_synthetic": false,
  "source": "production logs",
  "date_collected": "2024-06-13"
}
```

---

## 💡 Key Points

### **For Synthetic Traces (Current)**
- ✅ **Nothing stored in `datasets/`** (except code)
- ✅ Generated fresh each time
- ✅ Fast and reproducible
- ✅ Good for algorithm comparison

### **For Real Traces (Future)**
- 📁 Place files in `datasets/` directory
- 📄 Format: `.txt` (trace) + `.json` (metadata)
- 🔄 Loader will automatically detect and use them
- 🎯 Will give exact paper results (if same traces)

---

## 🚀 Quick Commands

### **Check Dataset Storage**
```bash
# See what's in datasets directory
ls -la datasets/

# See what's in results directory
ls -la results/
```

### **Check Disk Usage**
```bash
# Size of datasets directory
du -sh datasets/
# Output: ~20K (just code, no data)

# Size of results directory (after experiments)
du -sh results/
# Output: varies (depends on experiments run)
```

### **Generate and Save a Dataset**
```bash
python << EOF
from datasets.dataset_loader import DatasetLoader

loader = DatasetLoader()
trace, metadata = loader.load_trace('online-qa', 100000)
loader.save_trace(trace, 'online-qa', metadata)
print(f"Saved {len(trace)} accesses to datasets/online-qa.txt")
EOF

# Now check
ls -lh datasets/online-qa.txt
```

---

## 📊 Summary

| Item | Location | Stored? | Purpose |
|------|----------|---------|---------|
| **Synthetic traces** | In memory | ❌ No | Generated on-the-fly |
| **Real traces** | `datasets/*.txt` | ✅ Yes (if you add them) | Optional |
| **Metadata** | `datasets/*_meta.json` | ✅ Yes (if you add them) | Optional |
| **Code** | `datasets/*.py` | ✅ Yes | Dataset loader |
| **Results** | `results/*/` | ✅ Yes | Experiment outputs |
| **Plots** | `results/*/*.png` | ✅ Yes | Visualizations |

---

## 🎯 Bottom Line

**Datasets are NOT stored on disk** - they're generated in memory each time you run an experiment. This is by design for convenience and reproducibility.

**Only results are saved** - in the `results/` directory.

**To use real traces**: Place them in `datasets/` directory and they'll be automatically detected.
