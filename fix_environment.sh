#!/bin/bash
# Fix environment issues with OpenBLAS and package conflicts

ENV_NAME="lcr_reproduction"

echo "========================================="
echo "Fixing Environment Issues"
echo "========================================="

# Activate environment
source $(conda info --base)/etc/profile.d/conda.sh
conda activate ${ENV_NAME}

# Uninstall conflicting packages from user directory
echo -e "\n1. Removing conflicting user-installed packages..."
pip uninstall -y numpy scipy scikit-learn pandas matplotlib

# Reinstall in conda environment with --ignore-installed
echo -e "\n2. Reinstalling packages in conda environment..."
pip install --ignore-installed --no-cache-dir -r requirements.txt

# Set environment variables to limit OpenBLAS threads
echo -e "\n3. Configuring OpenBLAS thread limits..."
conda env config vars set OMP_NUM_THREADS=4
conda env config vars set OPENBLAS_NUM_THREADS=4
conda env config vars set MKL_NUM_THREADS=4
conda env config vars set NUMEXPR_NUM_THREADS=4

echo -e "\n========================================="
echo "Fix complete!"
echo "========================================="
echo ""
echo "IMPORTANT: Reactivate the environment for changes to take effect:"
echo "  conda deactivate"
echo "  conda activate ${ENV_NAME}"
echo ""
echo "Then try running the test again:"
echo "  bash scripts/quick_test.sh"
