#!/bin/bash
# Run LLM workload experiments (mimics paper's LLM results)

set -e

ENV_NAME="lcr_reproduction"

echo "========================================="
echo "Running LLM Workload Experiments"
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

mkdir -p results/llm_workloads

# Experiment 1: Online-QA (High skew, small cache)
echo -e "\n[1/3] Online-QA Dataset"
echo "-----------------------------------------------------------"
python experiments/run_comparison.py \
    --dataset online-qa \
    --num-accesses 100000 \
    --output-dir results/llm_workloads/online-qa

# Experiment 2: Aibrix-Synthetic (Very high skew)
echo -e "\n[2/3] Aibrix-Synthetic Dataset"
echo "-----------------------------------------------------------"
python experiments/run_comparison.py \
    --dataset aibrix-synthetic \
    --num-accesses 100000 \
    --output-dir results/llm_workloads/aibrix-synthetic

# Experiment 3: Qwen-Bailian (High skew)
echo -e "\n[3/3] Qwen-Bailian Dataset"
echo "-----------------------------------------------------------"
python experiments/run_comparison.py \
    --dataset qwen-bailian \
    --num-accesses 100000 \
    --output-dir results/llm_workloads/qwen-bailian

echo -e "\n========================================="
echo "LLM Experiments Complete!"
echo "========================================="
echo ""
echo "Results saved in: results/llm_workloads/"
echo ""
echo "Datasets tested:"
echo "  - Online-QA (cache ratios: 1%, 2%, 3%)"
echo "  - Aibrix-Synthetic (cache ratios: 1%, 2%, 3%)"
echo "  - Qwen-Bailian (cache ratios: 1%, 2%, 3%)"
echo ""
echo "Expected: 20-28% OPT-LRU gap at 1% cache ratio"
