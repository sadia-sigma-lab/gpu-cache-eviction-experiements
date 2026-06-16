#!/bin/bash
# Visualize all dataset traces

set -e

ENV_NAME="lcr_reproduction"

echo "========================================="
echo "Visualizing Dataset Traces"
echo "========================================="

# Activate environment
if conda env list | grep -q "^${ENV_NAME} "; then
    source $(conda info --base)/etc/profile.d/conda.sh
    conda activate ${ENV_NAME}
    export OMP_NUM_THREADS=4
    export OPENBLAS_NUM_THREADS=4
    export PYTHONNOUSERSITE=1
else
    echo "ERROR: Environment not found. Run: bash scripts/setup_environment.sh"
    exit 1
fi

# Create visualizations directory
mkdir -p visualizations

echo -e "\nGenerating visualizations..."
cd datasets
python visualize_traces.py

echo -e "\n========================================="
echo "Visualization Complete!"
echo "========================================="
echo ""
echo "Visualizations saved in: visualizations/"
echo ""
echo "Generated files:"
ls -lh ../visualizations/*.png
echo ""
echo "View the images:"
echo "  - Individual: visualizations/<dataset>_analysis.png"
echo "  - Comparison: visualizations/dataset_comparison.png"
