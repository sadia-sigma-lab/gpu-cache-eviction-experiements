"""
Dataset Loader for LLM and DLRM Workloads

Loads real traces from the paper's datasets when available,
or generates synthetic traces with similar characteristics.
"""

import numpy as np
import os
from typing import List, Dict, Tuple, Optional
import json


class DatasetLoader:
    """
    Loads cache access traces for experiments.

    Supports:
    - Real traces (if available)
    - Synthetic traces with configurable patterns
    """

    def __init__(self, data_dir: str = "./datasets"):
        """
        Initialize dataset loader.

        Args:
            data_dir: Directory containing dataset files
        """
        self.data_dir = data_dir
        os.makedirs(data_dir, exist_ok=True)

    def load_trace(
        self,
        dataset_name: str,
        num_accesses: Optional[int] = None
    ) -> Tuple[List[int], Dict]:
        """
        Load a trace by name.

        Args:
            dataset_name: Name of dataset
            num_accesses: Limit to this many accesses (None = all)

        Returns:
            Tuple of (trace, metadata)
        """
        # Try to load real trace
        trace_file = os.path.join(self.data_dir, f"{dataset_name}.txt")
        metadata_file = os.path.join(self.data_dir, f"{dataset_name}_meta.json")

        if os.path.exists(trace_file):
            print(f"Loading real trace: {dataset_name}")
            return self._load_real_trace(trace_file, metadata_file, num_accesses)
        else:
            print(f"Generating synthetic trace for: {dataset_name}")
            return self._generate_synthetic_trace(dataset_name, num_accesses)

    def _load_real_trace(
        self,
        trace_file: str,
        metadata_file: str,
        num_accesses: Optional[int]
    ) -> Tuple[List[int], Dict]:
        """Load real trace from file."""
        trace = []
        with open(trace_file, 'r') as f:
            for i, line in enumerate(f):
                if num_accesses and i >= num_accesses:
                    break
                trace.append(int(line.strip()))

        metadata = {}
        if os.path.exists(metadata_file):
            with open(metadata_file, 'r') as f:
                metadata = json.load(f)

        return trace, metadata

    def _generate_synthetic_trace(
        self,
        dataset_name: str,
        num_accesses: Optional[int]
    ) -> Tuple[List[int], Dict]:
        """
        Generate synthetic trace based on dataset characteristics.

        Mimics the access patterns of real datasets from the paper.
        """
        # Default parameters
        default_params = {
            'num_accesses': 50000,
            'num_keys': 5000,
            'zipf_param': 1.2
        }

        # Dataset-specific parameters (based on paper)
        dataset_configs = {
            # LLM workloads (high skew, small cache)
            'online-qa': {
                'num_accesses': 100000,
                'num_keys': 10000,
                'zipf_param': 1.5,  # High skew
                'description': 'LLM Q&A serving traces',
                'type': 'llm'
            },
            'aibrix-synthetic': {
                'num_accesses': 100000,
                'num_keys': 8000,
                'zipf_param': 1.6,  # Very high skew
                'description': 'Synthetic LLM traces',
                'type': 'llm'
            },
            'qwen-bailian': {
                'num_accesses': 100000,
                'num_keys': 12000,
                'zipf_param': 1.4,  # High skew
                'description': 'Qwen model serving traces',
                'type': 'llm'
            },

            # DLRM workloads (lower skew, larger cache)
            'ad-ctr-user': {
                'num_accesses': 200000,
                'num_keys': 20000,
                'zipf_param': 0.8,  # Lower skew
                'description': 'Ad CTR prediction traces',
                'type': 'dlrm'
            },
            'qb-video': {
                'num_accesses': 200000,
                'num_keys': 25000,
                'zipf_param': 0.9,  # Lower skew
                'description': 'Video recommendation traces',
                'type': 'dlrm'
            },

            # General synthetic
            'synthetic': default_params
        }

        # Get config for this dataset
        config = dataset_configs.get(
            dataset_name.lower(),
            default_params
        )

        # Override num_accesses if specified
        if num_accesses:
            config['num_accesses'] = num_accesses

        # Generate trace
        trace = self._zipf_trace(
            config['num_accesses'],
            config['num_keys'],
            config['zipf_param']
        )

        # Create metadata
        metadata = {
            'dataset': dataset_name,
            'num_accesses': len(trace),
            'num_unique_keys': len(set(trace)),
            'zipf_param': config['zipf_param'],
            'type': config.get('type', 'synthetic'),
            'description': config.get('description', 'Synthetic trace'),
            'is_synthetic': True
        }

        return trace, metadata

    def _zipf_trace(
        self,
        num_accesses: int,
        num_keys: int,
        zipf_param: float
    ) -> List[int]:
        """
        Generate Zipf-distributed access trace.

        Args:
            num_accesses: Total number of accesses
            num_keys: Number of unique keys
            zipf_param: Zipf parameter (higher = more skewed)

        Returns:
            List of key accesses
        """
        ranks = np.arange(1, num_keys + 1)
        probabilities = 1.0 / (ranks ** zipf_param)
        probabilities /= probabilities.sum()

        trace = np.random.choice(num_keys, size=num_accesses, p=probabilities)
        return trace.tolist()

    def save_trace(
        self,
        trace: List[int],
        dataset_name: str,
        metadata: Optional[Dict] = None
    ):
        """
        Save trace to file for reuse.

        Args:
            trace: Access trace
            dataset_name: Name to save as
            metadata: Optional metadata to save
        """
        trace_file = os.path.join(self.data_dir, f"{dataset_name}.txt")
        metadata_file = os.path.join(self.data_dir, f"{dataset_name}_meta.json")

        # Save trace
        with open(trace_file, 'w') as f:
            for key in trace:
                f.write(f"{key}\n")

        # Save metadata
        if metadata:
            with open(metadata_file, 'w') as f:
                json.dump(metadata, f, indent=2)

        print(f"Saved trace: {trace_file}")

    def list_available_datasets(self) -> List[str]:
        """
        List all available datasets.

        Returns:
            List of dataset names
        """
        datasets = []

        # Real traces
        if os.path.exists(self.data_dir):
            for filename in os.listdir(self.data_dir):
                if filename.endswith('.txt'):
                    datasets.append(filename.replace('.txt', ''))

        # Synthetic datasets
        synthetic = [
            'online-qa', 'aibrix-synthetic', 'qwen-bailian',
            'ad-ctr-user', 'qb-video', 'synthetic'
        ]

        return list(set(datasets + synthetic))

    def get_recommended_cache_ratios(self, dataset_name: str) -> List[float]:
        """
        Get recommended cache ratios for a dataset.

        Args:
            dataset_name: Name of dataset

        Returns:
            List of cache ratios to test
        """
        llm_ratios = [0.01, 0.02, 0.03]  # 1%, 2%, 3%
        dlrm_ratios = [0.02, 0.05, 0.10]  # 2%, 5%, 10%

        if 'llm' in dataset_name.lower() or any(
            name in dataset_name.lower()
            for name in ['online-qa', 'aibrix', 'qwen', 'bailian']
        ):
            return llm_ratios
        elif 'dlrm' in dataset_name.lower() or any(
            name in dataset_name.lower()
            for name in ['ad-ctr', 'qb-video', 'ctr']
        ):
            return dlrm_ratios
        else:
            return [0.02, 0.05, 0.10]


# Convenience functions
def load_llm_trace(dataset_name: str = 'online-qa', num_accesses: int = 100000):
    """Load LLM workload trace."""
    loader = DatasetLoader()
    return loader.load_trace(dataset_name, num_accesses)


def load_dlrm_trace(dataset_name: str = 'ad-ctr-user', num_accesses: int = 200000):
    """Load DLRM workload trace."""
    loader = DatasetLoader()
    return loader.load_trace(dataset_name, num_accesses)


def load_trace(dataset_name: str, num_accesses: Optional[int] = None):
    """Load any trace by name."""
    loader = DatasetLoader()
    return loader.load_trace(dataset_name, num_accesses)
