# ✅ Updated for Conda Environment Management

## What Changed

The reproduction pipeline now uses **conda** instead of venv for better environment management.

## Key Benefits

✅ **Activate from anywhere** - No need to navigate to project directory  
✅ **Named environment** - `conda activate lcr_reproduction` (not path-based)  
✅ **Project-specific** - Dedicated environment just for this project  
✅ **Easy management** - Simple to create, activate, and remove  
✅ **Better isolation** - Separate from system Python and other projects  

---

## Quick Start

### First Time Setup

```bash
cd "KV cache/lcr_reproduction"
bash scripts/setup_environment.sh
```

**Output:**
```
=========================================
Setting up LCR Reproduction Environment
=========================================

Creating conda environment: lcr_reproduction
...
Setup complete!

To activate the environment anytime, run:
  conda activate lcr_reproduction
```

### Activate Environment (Anytime, Anywhere)

**Option 1 - From anywhere:**
```bash
conda activate lcr_reproduction
```

**Option 2 - Quick helper (from project dir):**
```bash
cd "KV cache/lcr_reproduction"
source activate.sh
```

### Run Experiments

```bash
# After activating environment
bash scripts/quick_test.sh
# or
bash scripts/run_all_experiments.sh
```

### Deactivate When Done

```bash
conda deactivate
```

---

## Updated Files

### Scripts (Auto-activate)
- ✅ `scripts/setup_environment.sh` - Creates conda environment
- ✅ `scripts/quick_test.sh` - Auto-activates before running
- ✅ `scripts/run_all_experiments.sh` - Auto-activates before running

### New Files
- ✅ `activate.sh` - Quick activation helper
- ✅ `CONDA_SETUP_GUIDE.md` - Detailed conda guide

### Updated Documentation
- ✅ `README.md` - Updated with conda instructions
- ✅ `00_START_HERE_FIRST.md` - Updated activation steps
- ✅ `REPRODUCTION_GUIDE.md` - Updated setup section

---

## Environment Details

**Name:** `lcr_reproduction`  
**Python:** 3.9  
**Type:** Conda environment (not venv)  
**Location:** Managed by conda (typically `~/miniconda3/envs/lcr_reproduction`)

---

## Common Commands

```bash
# Create environment (first time)
bash scripts/setup_environment.sh

# Activate
conda activate lcr_reproduction

# Check if active (prompt shows environment name)
(lcr_reproduction) user@host:~$

# List all conda environments
conda env list

# Deactivate
conda deactivate

# Remove environment (if needed)
conda env remove -n lcr_reproduction
```

---

## Advantages Over Venv

| Feature | Old (venv) | New (conda) |
|---------|------------|-------------|
| Activation | `source venv/bin/activate` | `conda activate lcr_reproduction` |
| From anywhere | ❌ Need to cd to project | ✅ Works from anywhere |
| Environment name | ❌ Path-based | ✅ Named `lcr_reproduction` |
| Easy removal | ❌ Manual deletion | ✅ `conda env remove -n ...` |
| Multiple terminals | ⚠️ Need same path | ✅ Just activate |

---

## Workflow Examples

### Daily Use

```bash
# Start work (from anywhere)
conda activate lcr_reproduction

# Navigate to project
cd "KV cache/lcr_reproduction"

# Run experiments
python experiments/run_comparison.py --num-accesses 50000 ...

# Done
conda deactivate
```

### Quick Test

```bash
# Option 1: Scripts handle activation
cd "KV cache/lcr_reproduction"
bash scripts/quick_test.sh  # Auto-activates

# Option 2: Manual activation
conda activate lcr_reproduction
cd "KV cache/lcr_reproduction"
python experiments/run_comparison.py ...
conda deactivate
```

### Multiple Sessions

```bash
# Terminal 1
conda activate lcr_reproduction
bash scripts/run_all_experiments.sh

# Terminal 2 (parallel work)
conda activate lcr_reproduction
jupyter notebook

# Both use same environment!
```

---

## Migration Notes

If you had old venv setup:

```bash
# 1. Remove old venv (if exists)
rm -rf venv

# 2. Create new conda environment
bash scripts/setup_environment.sh

# 3. Use new activation method
conda activate lcr_reproduction
```

---

## Troubleshooting

### "conda: command not found"

**Solution:** Install conda first
```bash
# Download Miniconda
wget https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-x86_64.sh
bash Miniconda3-latest-Linux-x86_64.sh
```

### "Environment not found"

**Solution:** Create it
```bash
cd "KV cache/lcr_reproduction"
bash scripts/setup_environment.sh
```

### Can't activate

**Solution:** Initialize conda
```bash
conda init bash
source ~/.bashrc
```

---

## Documentation References

For more details, see:

- **CONDA_SETUP_GUIDE.md** - Complete conda guide
- **00_START_HERE_FIRST.md** - Updated quick start
- **README.md** - Updated overview
- **REPRODUCTION_GUIDE.md** - Updated detailed guide

---

**Everything now uses conda for better environment management! 🎉**
