#!/bin/bash
# Run all experiments to reproduce paper results

set -e

echo "========================================="
echo "Running LCR Reproduction Experiments"
echo "========================================="

# Environment name
ENV_NAME="lcr_reproduction"

# Check if conda environment exists and activate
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

# Create results directory
mkdir -p results

# Experiment 1: Synthetic workload with varying cache ratios
echo -e "\n[Experiment 1] Synthetic workload - varying cache ratios"
echo "-----------------------------------------------------------"
python experiments/run_comparison.py \
    --num-accesses 50000 \
    --num-keys 5000 \
    --cache-ratios 0.01 0.02 0.03 0.05 0.10 \
    --zipf-param 1.2 \
    --output-dir results/exp1_synthetic

# Experiment 2: High skew workload (mimics LLM patterns)
echo -e "\n[Experiment 2] High skew workload (LLM-like)"
echo "-----------------------------------------------------------"
python experiments/run_comparison.py \
    --num-accesses 100000 \
    --num-keys 10000 \
    --cache-ratios 0.01 0.02 0.03 \
    --zipf-param 1.5 \
    --output-dir results/exp2_llm_like

# Experiment 3: Low skew workload (mimics DLRM patterns)
echo -e "\n[Experiment 3] Low skew workload (DLRM-like)"
echo "-----------------------------------------------------------"
python experiments/run_comparison.py \
    --num-accesses 100000 \
    --num-keys 10000 \
    --cache-ratios 0.02 0.05 0.10 \
    --zipf-param 0.8 \
    --output-dir results/exp3_dlrm_like

# Experiment 4: With LightGBM predictor
echo -e "\n[Experiment 4] LightGBM predictor comparison"
echo "-----------------------------------------------------------"
python experiments/run_comparison.py \
    --num-accesses 50000 \
    --num-keys 5000 \
    --cache-ratios 0.02 0.05 0.10 \
    --zipf-param 1.2 \
    --use-lightgbm \
    --output-dir results/exp4_lightgbm

# Experiment 5: Large scale test
echo -e "\n[Experiment 5] Large scale test"
echo "-----------------------------------------------------------"
python experiments/run_comparison.py \
    --num-accesses 200000 \
    --num-keys 20000 \
    --cache-ratios 0.01 0.05 0.10 \
    --zipf-param 1.2 \
    --output-dir results/exp5_large_scale

echo -e "\n========================================="
echo "All experiments complete!"
echo "========================================="
echo ""
echo "Results saved in results/ directory"
echo ""
echo "Summary of experiments:"
echo "  - Experiment 1: Synthetic workload baseline"
echo "  - Experiment 2: LLM-like access patterns"
echo "  - Experiment 3: DLRM-like access patterns"
echo "  - Experiment 4: With ML predictor"
echo "  - Experiment 5: Large scale test"
