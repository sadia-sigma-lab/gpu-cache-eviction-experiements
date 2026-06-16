#!/bin/bash
# Train LightGBM predictor on datasets

set -e

ENV_NAME="lcr_reproduction"

echo "========================================="
echo "Training LightGBM Predictor"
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

# Create output directory
mkdir -p models/saved

# Train on single dataset
echo -e "\nTraining on online-qa dataset..."
python models/train_predictor.py --dataset online-qa --num-accesses 100000

echo -e "\n========================================="
echo "Training Complete!"
echo "========================================="
echo ""
echo "Model saved to: models/saved/online-qa_predictor.pkl"
echo ""
echo "To train on all datasets:"
echo "  python models/train_predictor.py --train-all"
echo ""
echo "To compare predictors:"
echo "  python models/train_predictor.py --dataset online-qa --compare"
