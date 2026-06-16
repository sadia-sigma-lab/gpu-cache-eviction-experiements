#!/bin/bash
# Quick test to verify installation and basic functionality

set -e

echo "========================================="
echo "Running Quick Test"
echo "========================================="

# Environment name
ENV_NAME="lcr_reproduction"

# Check if conda environment exists
if conda env list | grep -q "^${ENV_NAME} "; then
    echo "Activating conda environment: ${ENV_NAME}"
    source $(conda info --base)/etc/profile.d/conda.sh
    conda activate ${ENV_NAME}

    # Set thread limits to avoid OpenBLAS issues
    export OMP_NUM_THREADS=4
    export OPENBLAS_NUM_THREADS=4
    export MKL_NUM_THREADS=4
    export NUMEXPR_NUM_THREADS=4

    # Ensure we use conda environment packages, not user-installed
    export PYTHONNOUSERSITE=1
else
    echo "ERROR: Conda environment '${ENV_NAME}' not found!"
    echo "Please run: bash scripts/setup_environment.sh"
    exit 1
fi

# Run small experiment
echo -e "\nRunning small-scale test..."
python experiments/run_comparison.py \
    --num-accesses 5000 \
    --num-keys 500 \
    --cache-ratios 0.02 0.05 0.10 \
    --zipf-param 1.2 \
    --output-dir results/quick_test

echo -e "\n========================================="
echo "Quick test complete!"
echo "========================================="
echo ""
echo "If you see results above, the installation is working correctly."
echo "Check results/quick_test/ for output files."
echo ""
echo "To deactivate: conda deactivate"
