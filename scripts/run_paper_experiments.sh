#!/bin/bash
# Run all experiments from the paper with proper datasets

set -e

ENV_NAME="lcr_reproduction"

echo "╔══════════════════════════════════════════════════════════╗"
echo "║     Running Complete Paper Reproduction Experiments      ║"
echo "║         (All LLM and DLRM Workloads)                     ║"
echo "╚══════════════════════════════════════════════════════════╝"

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

# Run LLM experiments
echo -e "\n━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "PART 1: LLM Workloads"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
bash scripts/run_llm_experiments.sh

# Run DLRM experiments
echo -e "\n━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "PART 2: DLRM Workloads"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
bash scripts/run_dlrm_experiments.sh

echo -e "\n╔══════════════════════════════════════════════════════════╗"
echo "║              All Experiments Complete! ✓                  ║"
echo "╚══════════════════════════════════════════════════════════╝"
echo ""
echo "Results Structure:"
echo "  results/"
echo "    ├── llm_workloads/"
echo "    │   ├── online-qa/"
echo "    │   ├── aibrix-synthetic/"
echo "    │   └── qwen-bailian/"
echo "    └── dlrm_workloads/"
echo "        ├── ad-ctr-user/"
echo "        └── qb-video/"
echo ""
echo "Each directory contains:"
echo "  - results.json           (numerical results)"
echo "  - hit_rate_comparison.png (visualization)"
echo ""
echo "View results:"
echo "  cat results/llm_workloads/online-qa/results.json"
echo "  open results/llm_workloads/online-qa/hit_rate_comparison.png"
