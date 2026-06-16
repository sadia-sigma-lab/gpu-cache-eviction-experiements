# LCR: Learning-Augmented Cache with Robustness - Reproduction Pipeline

This repository contains a complete reproduction pipeline for the paper:
**"Toward Robust and Efficient ML-Based GPU Caching for Modern Inference"**
(arXiv:2509.20979v2)

## Paper Overview

The paper introduces **LCR (Learning-augmented Cache with Robustness)**, built on top of the **LARU (Learning-Augmented LRU)** algorithm. Key contributions:

- **1-consistency**: Optimal performance when predictions are accurate
- **O(k)-robustness**: Bounded worst-case performance under prediction errors
- **Practical efficiency**: Low time/space overhead, compatible with existing systems
- **Real-world validation**: 
  - Up to 28.3% reduction in P99 TTFT for LLM workloads
  - Up to 24.2% throughput increase for DLRM workloads

## Repository Structure

```
lcr_reproduction/
├── algorithms/          # Core caching algorithms
│   ├── lru.py          # Baseline LRU implementation
│   ├── opt.py          # Offline optimal (OPT) algorithm
│   ├── laru.py         # Learning-Augmented LRU (main algorithm)
│   └── other_baselines.py  # FPB, HF, etc.
├── models/             # ML predictors
│   ├── predictor.py    # Base predictor interface
│   ├── lightgbm_predictor.py  # LightGBM-based predictor
│   └── feature_engineering.py # Feature extraction
├── datasets/           # Dataset loaders and traces
│   ├── llm_workloads.py    # LLM trace loaders
│   ├── dlrm_workloads.py   # DLRM trace loaders
│   └── trace_generator.py  # Synthetic trace generation
├── experiments/        # Experiment runners
│   ├── llm_experiments.py   # LLM caching experiments
│   ├── dlrm_experiments.py  # DLRM caching experiments
│   └── ablation_studies.py  # Ablation studies
├── evaluation/         # Metrics and visualization
│   ├── metrics.py      # Hit rate, TTFT, throughput
│   └── visualization.py # Plot generation
├── utils/              # Utilities
│   ├── cache_simulator.py  # Cache simulation framework
│   └── logging_utils.py    # Logging and tracking
├── configs/            # Configuration files
│   └── experiment_configs.yaml
└── scripts/            # Reproduction scripts
    ├── run_all_experiments.sh
    ├── setup_environment.sh
    └── download_datasets.sh
```

## Quick Start

### 1. Setup Environment (First Time Only)

```bash
cd "KV cache/lcr_reproduction"
bash scripts/setup_environment.sh
```

This creates a conda environment named `lcr_reproduction`.

### 2. Activate Environment (Anytime)

**Option A - From anywhere:**
```bash
conda activate lcr_reproduction
```

**Option B - From project directory:**
```bash
source activate.sh
```

**To deactivate:**
```bash
conda deactivate
```

### 2. Download Datasets

```bash
bash scripts/download_datasets.sh
```

### 3. Run All Experiments

```bash
bash scripts/run_all_experiments.sh
```

### 4. View Results

Results will be saved in `results/` directory with plots and metrics.

## Key Algorithms Implemented

### 1. LARU (Learning-Augmented LRU)
- Confidence-based prediction integration
- Adaptive adjustment between predictions and LRU priorities
- Guarantees 1-consistency and O(k)-robustness

### 2. Baselines
- **LRU**: Least Recently Used
- **OPT**: Offline optimal (for comparison)
- **FPB**: Follow Prediction Blindly
- **HF**: Heuristic-Filtered

## Experiments

### LLM Workloads
- Online-QA
- Aibrix-Synthetic
- Qwen-Bailian

### DLRM Workloads
- AD-CTR-User
- QB-video

### Cache Ratios
- LLM: 1%, 2%, 3%
- DLRM: 2%, 5%, 10%

## Metrics

- **Cache Hit Rate**: Percentage of accesses served from cache
- **TTFT (Time-to-First-Token) P99**: 99th percentile latency for LLM serving
- **Throughput**: Requests per second for DLRM workloads
- **Robustness**: Performance degradation under prediction errors

## Citation

```bibtex
@article{chen2026lcr,
  title={Toward Robust and Efficient ML-Based GPU Caching for Modern Inference},
  author={Chen, Peng and Zhang, Jiaji and Zhao, Hailiang and others},
  journal={arXiv preprint arXiv:2509.20979},
  year={2026}
}
```

## Contact

For questions or issues, please open an issue in this repository.
