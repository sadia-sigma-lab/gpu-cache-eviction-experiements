# Troubleshooting Guide

## Common Issues and Solutions

### Issue 1: OpenBLAS Thread Creation Errors

**Symptoms:**
```
OpenBLAS blas_thread_init: pthread_create failed for thread X of 64
Resource temporarily unavailable
RLIMIT_NPROC 256 current, 512 max
```

**Cause:** System has low process/thread limits, and OpenBLAS tries to create too many threads.

**Solution 1 - Quick Fix (Temporary):**
```bash
# Set environment variables before running
export OMP_NUM_THREADS=4
export OPENBLAS_NUM_THREADS=4
export MKL_NUM_THREADS=4
export NUMEXPR_NUM_THREADS=4

# Then run experiment
bash scripts/quick_test.sh
```

**Solution 2 - Permanent Fix:**
```bash
# Run the fix script
bash fix_environment.sh

# Reactivate environment
conda deactivate
conda activate lcr_reproduction
```

**Solution 3 - Add to your shell profile:**
```bash
# Add to ~/.bashrc or ~/.bash_profile
export OMP_NUM_THREADS=4
export OPENBLAS_NUM_THREADS=4
export MKL_NUM_THREADS=4
export NUMEXPR_NUM_THREADS=4
```

---

### Issue 2: NumPy Import Error / Package Conflicts

**Symptoms:**
```
ImportError: Error importing numpy: you should not try to import numpy from
        its source directory
```

or

```
ImportError: PyCapsule_Import could not import module "datetime"
```

**Cause:** NumPy or other packages are being loaded from user's `.local` directory instead of conda environment.

**Solution 1 - Use Fix Script:**
```bash
bash fix_environment.sh
conda deactivate
conda activate lcr_reproduction
```

**Solution 2 - Manual Fix:**
```bash
conda activate lcr_reproduction

# Remove conflicting packages
pip uninstall -y numpy scipy pandas scikit-learn matplotlib

# Reinstall in conda environment
pip install --ignore-installed --no-cache-dir numpy scipy pandas scikit-learn matplotlib

# Set environment to ignore user site-packages
export PYTHONNOUSERSITE=1
```

**Solution 3 - Recreate Environment:**
```bash
conda env remove -n lcr_reproduction
bash scripts/setup_environment.sh
```

---

### Issue 3: Segmentation Fault

**Symptoms:**
```
Segmentation fault (core dumped)
```

**Cause:** Usually related to OpenBLAS thread issues or package conflicts.

**Solution:**
```bash
# Fix both issues
bash fix_environment.sh
conda deactivate
conda activate lcr_reproduction

# Verify it works
python -c "import numpy; print('NumPy version:', numpy.__version__)"
```

---

### Issue 4: "Conda command not found"

**Symptoms:**
```
conda: command not found
```

**Solution:**
```bash
# Initialize conda
conda init bash
source ~/.bashrc

# Or use full path
/path/to/conda/bin/conda activate lcr_reproduction
```

---

### Issue 5: Environment Activation Doesn't Work

**Symptoms:**
Environment doesn't activate or packages not found after activation.

**Solution:**
```bash
# Make sure conda is initialized
conda init bash
source ~/.bashrc

# Try activation again
conda activate lcr_reproduction

# Verify correct environment
which python
# Should show: .../miniconda3/envs/lcr_reproduction/bin/python
```

---

### Issue 6: Out of Memory

**Symptoms:**
```
MemoryError
```

**Solution:**
```bash
# Reduce experiment size
python experiments/run_comparison.py \
    --num-accesses 5000 \    # Smaller trace
    --num-keys 500 \         # Fewer keys
    --cache-ratios 0.05      # Fewer ratios
```

---

### Issue 7: Slow Performance

**Symptoms:**
Experiments taking very long time.

**Solution:**
```bash
# 1. Reduce trace size
--num-accesses 10000  # Instead of 50000

# 2. Skip LightGBM (use simple predictor)
# Don't use --use-lightgbm flag

# 3. Fewer cache ratios
--cache-ratios 0.05 0.10  # Instead of many ratios
```

---

## Verification Commands

### Check Environment Setup

```bash
# 1. Check conda environment exists
conda env list | grep lcr_reproduction

# 2. Activate and check Python
conda activate lcr_reproduction
which python
# Should show conda env path

# 3. Check NumPy installation
python -c "import numpy; print(numpy.__file__)"
# Should show conda env path, NOT ~/.local

# 4. Check thread limits
echo $OMP_NUM_THREADS
# Should show: 4

# 5. Test imports
python -c "import numpy, pandas, matplotlib, sklearn; print('All imports OK')"
```

### Check Package Conflicts

```bash
conda activate lcr_reproduction

# Check where packages are installed
pip show numpy | grep Location
# Should show: .../envs/lcr_reproduction/...

# List all packages
conda list | grep numpy
```

---

## Complete Reset (Last Resort)

If nothing works, completely reset:

```bash
# 1. Remove environment
conda env remove -n lcr_reproduction

# 2. Clean pip cache
pip cache purge

# 3. Remove user-installed packages (CAREFUL!)
pip uninstall -y numpy scipy pandas scikit-learn matplotlib

# 4. Recreate environment
cd "KV cache/lcr_reproduction"
bash scripts/setup_environment.sh

# 5. Reactivate
conda activate lcr_reproduction

# 6. Verify
python -c "import numpy; print('NumPy OK:', numpy.__version__)"
```

---

## Prevention

To avoid these issues in the future:

1. **Always use conda environment:**
   ```bash
   conda activate lcr_reproduction
   ```

2. **Don't install packages globally:**
   ```bash
   # DON'T do this:
   pip install --user numpy
   
   # DO this instead:
   conda activate lcr_reproduction
   pip install numpy
   ```

3. **Set thread limits in your profile:**
   ```bash
   echo 'export OMP_NUM_THREADS=4' >> ~/.bashrc
   echo 'export OPENBLAS_NUM_THREADS=4' >> ~/.bashrc
   ```

4. **Use the provided scripts:**
   - They handle environment activation
   - They set correct environment variables
   - They ensure package isolation

---

## Getting Help

If problems persist:

1. **Check which packages are being used:**
   ```bash
   conda activate lcr_reproduction
   python -c "import numpy; print(numpy.__file__)"
   ```

2. **Check environment variables:**
   ```bash
   env | grep -E '(OMP|OPENBLAS|MKL|PYTHON)'
   ```

3. **Run with verbose output:**
   ```bash
   python -v experiments/run_comparison.py ... 2>&1 | head -100
   ```

4. **Check system limits:**
   ```bash
   ulimit -a
   ```

---

## Quick Reference

```bash
# Fix all issues
bash fix_environment.sh
conda deactivate
conda activate lcr_reproduction

# Set thread limits (if fix script doesn't work)
export OMP_NUM_THREADS=4
export OPENBLAS_NUM_THREADS=4
export PYTHONNOUSERSITE=1

# Test
python -c "import numpy; print('OK')"

# Run experiment
bash scripts/quick_test.sh
```
