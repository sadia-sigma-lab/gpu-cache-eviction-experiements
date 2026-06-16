#!/bin/bash
# Run DLRM workload experiments (mimics paper's DLRM results)

set -e

ENV_NAME="lcr_reproduction"

echo "========================================="
echo "Running DLRM Workload Experiments"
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

mkdir -p results/dlrm_workloads

# Experiment 1: AD-CTR-User (Lower skew, larger cache)
echo -e "\n[1/2] AD-CTR-User Dataset"
echo "-----------------------------------------------------------"
python experiments/run_comparison.py \
    --dataset ad-ctr-user \
    --num-accesses 200000 \
    --output-dir results/dlrm_workloads/ad-ctr-user

# Experiment 2: QB-video (Lower skew, larger cache)
echo -e "\n[2/2] QB-video Dataset"
echo "-----------------------------------------------------------"
python experiments/run_comparison.py \
    --dataset qb-video \
    --num-accesses 200000 \
    --output-dir results/dlrm_workloads/qb-video

echo -e "\n========================================="
echo "DLRM Experiments Complete!"
echo "========================================="
echo ""
echo "Results saved in: results/dlrm_workloads/"
echo ""
echo "Datasets tested:"
echo "  - AD-CTR-User (cache ratios: 2%, 5%, 10%)"
echo "  - QB-video (cache ratios: 2%, 5%, 10%)"
echo ""
echo "Expected: 15-23% OPT-LRU gap at 2% cache ratio"
