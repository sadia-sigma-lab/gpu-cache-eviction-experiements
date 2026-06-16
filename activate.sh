#!/bin/bash
# Quick activation script for LCR reproduction environment
# Usage: source activate.sh

ENV_NAME="lcr_reproduction"

# Check if conda is available
if ! command -v conda &> /dev/null; then
    echo "ERROR: conda not found!"
    echo "Please install conda or miniconda first."
    return 1 2>/dev/null || exit 1
fi

# Check if environment exists
if conda env list | grep -q "^${ENV_NAME} "; then
    echo "Activating conda environment: ${ENV_NAME}"
    source $(conda info --base)/etc/profile.d/conda.sh
    conda activate ${ENV_NAME}
    echo "Environment activated!"
    echo ""
    echo "Quick commands:"
    echo "  - Run quick test: bash scripts/quick_test.sh"
    echo "  - Run all experiments: bash scripts/run_all_experiments.sh"
    echo "  - Deactivate: conda deactivate"
else
    echo "ERROR: Conda environment '${ENV_NAME}' not found!"
    echo ""
    echo "To create it, run:"
    echo "  bash scripts/setup_environment.sh"
    return 1 2>/dev/null || exit 1
fi
