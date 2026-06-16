"""
Train LightGBM Predictor for Cache Access Prediction

This script trains a LightGBM model to predict next access times
for cache entries based on historical access patterns.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
import matplotlib.pyplot as plt
from typing import List, Dict
import json
import argparse

from models.lightgbm_predictor import LightGBMPredictor, prepare_training_data_from_trace
from models.predictor import SimplePredictor
from datasets.dataset_loader import load_trace


def train_on_dataset(
    dataset_name: str,
    num_accesses: int = 100000,
    train_split: float = 0.7,
    output_dir: str = "models/saved"
):
    """
    Train LightGBM predictor on a dataset.

    Args:
        dataset_name: Name of dataset to train on
        num_accesses: Number of accesses to use
        train_split: Fraction of data for training (rest for validation)
        output_dir: Directory to save trained model

    Returns:
        Trained predictor and validation metrics
    """
    print(f"\n{'='*60}")
    print(f"Training LightGBM on: {dataset_name}")
    print(f"{'='*60}")

    # Load trace
    print(f"\n1. Loading dataset...")
    trace, metadata = load_trace(dataset_name, num_accesses)
    print(f"   Loaded {len(trace)} accesses, {len(set(trace))} unique keys")
    print(f"   Dataset type: {metadata.get('type', 'unknown')}")

    # Split train/validation
    split_idx = int(len(trace) * train_split)
    train_trace = trace[:split_idx]
    val_trace = trace[split_idx:]
    print(f"\n2. Split data:")
    print(f"   Training: {len(train_trace)} accesses")
    print(f"   Validation: {len(val_trace)} accesses")

    # Prepare training data
    print(f"\n3. Extracting features...")
    training_data = prepare_training_data_from_trace(train_trace)
    print(f"   Generated {len(training_data)} training examples")

    # Train predictor
    print(f"\n4. Training LightGBM model...")
    predictor = LightGBMPredictor(
        n_estimators=100,
        learning_rate=0.1,
        max_depth=6,
        num_leaves=31
    )
    predictor.train(training_data)

    # Validate
    print(f"\n5. Validating on held-out data...")
    val_metrics = evaluate_predictor(predictor, val_trace)

    print(f"\n6. Validation Results:")
    print(f"   MAE:  {val_metrics['mae']:.2f}")
    print(f"   RMSE: {val_metrics['rmse']:.2f}")
    print(f"   R²:   {val_metrics['r2']:.4f}")

    # Feature importance
    print(f"\n7. Feature Importance:")
    importance = predictor.get_feature_importance()
    for feature, score in sorted(importance.items(), key=lambda x: x[1], reverse=True)[:5]:
        print(f"   {feature:20s}: {score:.2f}")

    # Save model
    os.makedirs(output_dir, exist_ok=True)
    model_path = os.path.join(output_dir, f'{dataset_name}_predictor.pkl')
    predictor.save(model_path)
    print(f"\n8. Model saved to: {model_path}")

    # Save metadata
    metadata_path = os.path.join(output_dir, f'{dataset_name}_predictor_meta.json')
    with open(metadata_path, 'w') as f:
        json.dump({
            'dataset': dataset_name,
            'num_accesses': num_accesses,
            'train_samples': len(training_data),
            'val_metrics': val_metrics,
            'feature_importance': importance
        }, f, indent=2)
    print(f"   Metadata saved to: {metadata_path}")

    return predictor, val_metrics


def evaluate_predictor(predictor, trace: List[int]) -> Dict:
    """
    Evaluate predictor on a trace.

    Args:
        predictor: Trained predictor
        trace: Validation trace

    Returns:
        Dictionary of metrics
    """
    predictions = []
    actuals = []

    # Build next access map
    next_access = {}
    for i in range(len(trace) - 1, -1, -1):
        key = trace[i]
        if key not in next_access:
            next_access[key] = []
        next_access[key].append(i)

    for key in next_access:
        next_access[key].reverse()

    # Predict for each access
    for i, key in enumerate(trace):
        # Get actual next access time
        key_accesses = next_access.get(key, [])
        future_accesses = [t for t in key_accesses if t > i]

        if future_accesses:
            actual = future_accesses[0] - i
        else:
            continue  # Skip if no future access

        # Get prediction
        try:
            predicted = predictor.predict(key, context=None)
            predictions.append(predicted)
            actuals.append(actual)
        except:
            continue

    # Calculate metrics
    if len(predictions) > 0:
        predictions = np.array(predictions)
        actuals = np.array(actuals)

        mae = np.mean(np.abs(predictions - actuals))
        rmse = np.sqrt(np.mean((predictions - actuals) ** 2))

        # R² score
        ss_res = np.sum((actuals - predictions) ** 2)
        ss_tot = np.sum((actuals - np.mean(actuals)) ** 2)
        r2 = 1 - (ss_res / ss_tot) if ss_tot > 0 else 0

        return {
            'mae': float(mae),
            'rmse': float(rmse),
            'r2': float(r2),
            'num_predictions': len(predictions)
        }
    else:
        return {
            'mae': 0,
            'rmse': 0,
            'r2': 0,
            'num_predictions': 0
        }


def compare_predictors(
    dataset_name: str,
    num_accesses: int = 50000,
    output_dir: str = "visualizations"
):
    """
    Compare simple predictor vs trained LightGBM.

    Args:
        dataset_name: Dataset to test on
        num_accesses: Number of accesses
        output_dir: Where to save plots
    """
    print(f"\n{'='*60}")
    print(f"Comparing Predictors on: {dataset_name}")
    print(f"{'='*60}")

    # Load trace
    trace, _ = load_trace(dataset_name, num_accesses)
    split_idx = int(len(trace) * 0.7)
    train_trace = trace[:split_idx]
    val_trace = trace[split_idx:]

    # Train LightGBM
    print("\n1. Training LightGBM...")
    training_data = prepare_training_data_from_trace(train_trace)
    lgb_predictor = LightGBMPredictor()
    lgb_predictor.train(training_data)

    # Create simple predictor
    print("\n2. Creating Simple predictor...")
    simple_predictor = SimplePredictor()
    # Update it with training data
    for key in train_trace:
        simple_predictor.feature_extractor.update(key)

    # Evaluate both
    print("\n3. Evaluating on validation set...")
    lgb_metrics = evaluate_predictor(lgb_predictor, val_trace)
    simple_metrics = evaluate_predictor(simple_predictor, val_trace)

    print("\n4. Results:")
    print(f"\n   Simple Predictor:")
    print(f"      MAE:  {simple_metrics['mae']:.2f}")
    print(f"      RMSE: {simple_metrics['rmse']:.2f}")
    print(f"      R²:   {simple_metrics['r2']:.4f}")

    print(f"\n   LightGBM Predictor:")
    print(f"      MAE:  {lgb_metrics['mae']:.2f}")
    print(f"      RMSE: {lgb_metrics['rmse']:.2f}")
    print(f"      R²:   {lgb_metrics['r2']:.4f}")

    improvement = (simple_metrics['mae'] - lgb_metrics['mae']) / simple_metrics['mae'] * 100
    print(f"\n   Improvement: {improvement:.1f}% better MAE")

    # Plot comparison
    plot_predictor_comparison(lgb_metrics, simple_metrics, dataset_name, output_dir)


def plot_predictor_comparison(lgb_metrics, simple_metrics, dataset_name, output_dir):
    """Plot comparison of predictor performance."""
    os.makedirs(output_dir, exist_ok=True)

    metrics = ['MAE', 'RMSE']
    lgb_values = [lgb_metrics['mae'], lgb_metrics['rmse']]
    simple_values = [simple_metrics['mae'], simple_metrics['rmse']]

    x = np.arange(len(metrics))
    width = 0.35

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.bar(x - width/2, simple_values, width, label='Simple', color='skyblue', edgecolor='black')
    ax.bar(x + width/2, lgb_values, width, label='LightGBM', color='lightcoral', edgecolor='black')

    ax.set_ylabel('Error', fontsize=12)
    ax.set_title(f'Predictor Comparison: {dataset_name}', fontsize=14, fontweight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels(metrics)
    ax.legend()
    ax.grid(True, alpha=0.3, axis='y')

    # Add percentage improvement text
    improvement = (simple_values[0] - lgb_values[0]) / simple_values[0] * 100
    ax.text(0.5, 0.95, f'LightGBM: {improvement:.1f}% better MAE',
            transform=ax.transAxes, ha='center', va='top',
            bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))

    output_path = os.path.join(output_dir, f'{dataset_name}_predictor_comparison.png')
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    print(f"\n   Plot saved to: {output_path}")
    plt.close()


def train_all_datasets(output_dir: str = "models/saved"):
    """Train predictors on all datasets."""
    datasets = ['online-qa', 'aibrix-synthetic', 'qwen-bailian', 'ad-ctr-user', 'qb-video']

    print("\n" + "="*60)
    print("Training LightGBM on All Datasets")
    print("="*60)

    results = {}

    for dataset in datasets:
        predictor, metrics = train_on_dataset(dataset, num_accesses=100000, output_dir=output_dir)
        results[dataset] = metrics

    # Summary
    print("\n" + "="*60)
    print("Training Summary")
    print("="*60)

    for dataset, metrics in results.items():
        print(f"\n{dataset}:")
        print(f"  MAE:  {metrics['mae']:.2f}")
        print(f"  RMSE: {metrics['rmse']:.2f}")
        print(f"  R²:   {metrics['r2']:.4f}")


def main():
    parser = argparse.ArgumentParser(description='Train LightGBM predictor')

    parser.add_argument('--dataset', type=str, default='online-qa',
                        help='Dataset to train on')
    parser.add_argument('--num-accesses', type=int, default=100000,
                        help='Number of accesses to use')
    parser.add_argument('--train-split', type=float, default=0.7,
                        help='Fraction for training (rest for validation)')
    parser.add_argument('--output-dir', type=str, default='models/saved',
                        help='Output directory for trained models')
    parser.add_argument('--compare', action='store_true',
                        help='Compare with simple predictor')
    parser.add_argument('--train-all', action='store_true',
                        help='Train on all datasets')

    args = parser.parse_args()

    if args.train_all:
        train_all_datasets(args.output_dir)
    elif args.compare:
        compare_predictors(args.dataset, args.num_accesses, 'visualizations')
    else:
        train_on_dataset(args.dataset, args.num_accesses, args.train_split, args.output_dir)


if __name__ == '__main__':
    main()
