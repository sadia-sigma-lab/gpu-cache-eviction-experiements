# Conda Environment Setup Guide

## Why Conda?

This project uses **conda** instead of venv for several advantages:
- ✅ Project-specific environment (named `lcr_reproduction`)
- ✅ Activate from anywhere in your system
- ✅ No need to remember virtual environment paths
- ✅ Easy to manage and remove
- ✅ Better dependency management
- ✅ Works consistently across systems

---

## Quick Start

### 1. Create Environment (First Time Only)

```bash
cd "KV cache/lcr_reproduction"
bash scripts/setup_environment.sh
```

This creates a conda environment called `lcr_reproduction` with all dependencies.

### 2. Activate Environment (Anytime, Anywhere)

**Option A: From project directory**
```bash
source activate.sh
```

**Option B: From anywhere**
```bash
conda activate lcr_reproduction
```

### 3. Deactivate When Done

```bash
conda deactivate
```

---

## Detailed Instructions

### Creating the Environment

The setup script will:
1. Check if conda is installed
2. Create environment named `lcr_reproduction` with Python 3.9
3. Install all required packages from `requirements.txt`
4. Set up project directories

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

Conda environment 'lcr_reproduction' created successfully!

To activate the environment anytime, run:
  conda activate lcr_reproduction
```

### Using the Environment

After setup, activate whenever you want to work on the project:

```bash
# Activate
conda activate lcr_reproduction

# Your prompt will change to show:
(lcr_reproduction) user@host:~$

# Run experiments
python experiments/run_comparison.py --help

# Or use the scripts
bash scripts/quick_test.sh

# Deactivate when done
conda deactivate
```

### Quick Activation Helper

We provide a convenience script that activates the environment from the project directory:

```bash
cd "KV cache/lcr_reproduction"
source activate.sh
```

This is equivalent to `conda activate lcr_reproduction` but includes helpful reminders.

---

## Environment Management

### Check if Environment Exists

```bash
conda env list
# Look for 'lcr_reproduction' in the list
```

### View Installed Packages

```bash
conda activate lcr_reproduction
conda list
# or
pip list
```

### Update Packages

```bash
conda activate lcr_reproduction
pip install --upgrade -r requirements.txt
```

### Remove Environment

If you want to completely remove the environment:

```bash
conda env remove -n lcr_reproduction
```

Then you can recreate it anytime with `bash scripts/setup_environment.sh`

---

## Troubleshooting

### Issue: "conda: command not found"

**Solution:** Install conda first

```bash
# Download Miniconda (lightweight)
wget https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-x86_64.sh
bash Miniconda3-latest-Linux-x86_64.sh

# Or use existing conda installation
# Check if conda is in your PATH
echo $PATH | grep conda
```

### Issue: Environment exists but can't activate

**Solution:** Initialize conda for your shell

```bash
conda init bash
# Then restart your terminal or run:
source ~/.bashrc
```

### Issue: "Environment not found"

**Solution:** Create it first

```bash
cd "KV cache/lcr_reproduction"
bash scripts/setup_environment.sh
```

### Issue: Wrong Python version

**Solution:** Recreate environment

```bash
conda env remove -n lcr_reproduction
bash scripts/setup_environment.sh
```

---

## Why Not Venv?

While Python's built-in `venv` works, conda offers advantages:

| Feature | venv | conda |
|---------|------|-------|
| Activate from anywhere | ❌ Need full path | ✅ `conda activate name` |
| Named environments | ❌ Path-based | ✅ Named |
| System packages | ❌ Limited | ✅ Full conda ecosystem |
| Easy removal | ❌ Manual | ✅ One command |
| Version control | ❌ Harder | ✅ Built-in |

---

## Common Workflows

### Daily Development

```bash
# Start work
conda activate lcr_reproduction

# Run tests or experiments
python experiments/run_comparison.py ...

# Done for now
conda deactivate
```

### Running Experiments

```bash
# Activate
conda activate lcr_reproduction

# Quick test (5 min)
bash scripts/quick_test.sh

# Or full reproduction (30-60 min)
bash scripts/run_all_experiments.sh

# Check results
ls results/

# Deactivate
conda deactivate
```

### Multiple Sessions

You can activate the same environment in multiple terminals:

```bash
# Terminal 1
conda activate lcr_reproduction
python experiments/run_comparison.py --num-accesses 100000 ...

# Terminal 2 (simultaneously)
conda activate lcr_reproduction
jupyter notebook  # or any other task
```

---

## Best Practices

### ✅ DO:
- Activate environment before running any Python code
- Use `conda deactivate` when switching projects
- Keep environment name consistent (`lcr_reproduction`)
- Update packages periodically

### ❌ DON'T:
- Don't modify system Python
- Don't install packages without activating environment
- Don't create multiple environments for same project
- Don't forget to deactivate when done

---

## Environment Info

**Name:** `lcr_reproduction`  
**Python Version:** 3.9  
**Location:** Managed by conda (typically in `~/miniconda3/envs/` or `~/anaconda3/envs/`)

**Packages Installed:**
- numpy, pandas, scipy
- matplotlib, seaborn, plotly
- scikit-learn, lightgbm
- torch
- tqdm, pyyaml
- sortedcontainers
- jupyter, ipython

---

## Quick Reference Card

```bash
# Setup (first time only)
bash scripts/setup_environment.sh

# Activate (anytime)
conda activate lcr_reproduction

# Quick activation from project dir
source activate.sh

# Deactivate
conda deactivate

# Check environments
conda env list

# Remove environment
conda env remove -n lcr_reproduction
```

---

## Integration with Scripts

All provided scripts (`quick_test.sh`, `run_all_experiments.sh`) automatically:
1. Check if `lcr_reproduction` environment exists
2. Activate it if found
3. Run the experiments
4. Remind you to deactivate when done

You don't need to manually activate for these scripts!

Just run:
```bash
bash scripts/quick_test.sh
# Environment is automatically activated
```

---

**For more help, see:**
- `00_START_HERE_FIRST.md` - Getting started
- `REPRODUCTION_GUIDE.md` - Detailed instructions
- `README.md` - Project overview
