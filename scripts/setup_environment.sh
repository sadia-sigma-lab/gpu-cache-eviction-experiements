#!/bin/bash
# Setup script for LCR reproduction environment using conda

set -e

echo "========================================="
echo "Setting up LCR Reproduction Environment"
echo "========================================="

# Environment name
ENV_NAME="lcr_reproduction"

# Check if conda is available
if ! command -v conda &> /dev/null; then
    echo "ERROR: conda not found!"
    echo "Please install conda or miniconda first."
    exit 1
fi

# Check if environment already exists
if conda env list | grep -q "^${ENV_NAME} "; then
    echo -e "\nConda environment '${ENV_NAME}' already exists."
    read -p "Do you want to remove and recreate it? (y/N): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        echo "Removing existing environment..."
        conda env remove -n ${ENV_NAME} -y
    else
        echo "Using existing environment."
        echo "To activate: conda activate ${ENV_NAME}"
        exit 0
    fi
fi

# Create conda environment with Python 3.9
echo -e "\nCreating conda environment: ${ENV_NAME}"
conda create -n ${ENV_NAME} python=3.9 -y

# Activate environment
echo -e "\nActivating environment..."
source $(conda info --base)/etc/profile.d/conda.sh
conda activate ${ENV_NAME}

# Upgrade pip
echo -e "\nUpgrading pip..."
pip install --upgrade pip

# Install requirements (ignore user-installed packages)
echo -e "\nInstalling requirements..."
pip install --ignore-installed --no-cache-dir -r requirements.txt

# Configure OpenBLAS thread limits to avoid resource issues
echo -e "\nConfiguring thread limits..."
conda env config vars set OMP_NUM_THREADS=4
conda env config vars set OPENBLAS_NUM_THREADS=4
conda env config vars set MKL_NUM_THREADS=4
conda env config vars set NUMEXPR_NUM_THREADS=4

# Create necessary directories
echo -e "\nCreating directory structure..."
mkdir -p results
mkdir -p datasets
mkdir -p models/saved
mkdir -p logs

echo -e "\n========================================="
echo "Setup complete!"
echo "========================================="
echo ""
echo "Conda environment '${ENV_NAME}' created successfully!"
echo ""
echo "To activate the environment anytime, run:"
echo "  conda activate ${ENV_NAME}"
echo ""
echo "To deactivate:"
echo "  conda deactivate"
echo ""
echo "To run experiments:"
echo "  conda activate ${ENV_NAME}"
echo "  python experiments/run_comparison.py --help"
echo ""
echo "To remove this environment later:"
echo "  conda env remove -n ${ENV_NAME}"
