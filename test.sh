#!/bin/bash
# Quick test wrapper - verifies LARU outperforms LRU

cd "$(dirname "$0")"

echo "Running verification test..."
echo ""

conda run -n lcr_reproduction bash -c "
  export OMP_NUM_THREADS=4
  export OPENBLAS_NUM_THREADS=4
  export PYTHONNOUSERSITE=1
  python test_aggressive_model.py
"
