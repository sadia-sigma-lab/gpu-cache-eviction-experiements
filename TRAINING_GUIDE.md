# LightGBM Predictor Training Guide

## 🎯 Quick Start

### Train on Single Dataset

```bash
# Set environment
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4 PYTHONNOUSERSITE=1

# Train
python models/train_predictor.py --dataset online-qa
```

**Time**: ~2-5 minutes  
**Output**: Trained model in `models/saved/`

---

## 📚 Training Options

### **Option 1: Quick Training Script**

```bash
bash scripts/train_predictor.sh
```

Trains on `online-qa` dataset automatically.

---

### **Option 2: Train Specific Dataset**

```bash
python models/train_predictor.py \
    --dataset online-qa \
    --num-accesses 100000 \
    --output-dir models/saved
```

**Datasets available**:
- `online-qa` (LLM)
- `aibrix-synthetic` (LLM)
- `qwen-bailian` (LLM)
- `ad-ctr-user` (DLRM)
- `qb-video` (DLRM)

---

### **Option 3: Train All Datasets**

```bash
python models/train_predictor.py --train-all
```

Trains on all 5 datasets sequentially.

**Time**: ~10-20 minutes

---

### **Option 4: Compare Predictors**

```bash
python models/train_predictor.py \
    --dataset online-qa \
    --compare
```

Compares Simple predictor vs LightGBM.

---

## 🔬 Training Process

### **Step-by-Step**

```
1. Load Dataset
   ↓
2. Split Train/Validation (70/30)
   ↓
3. Extract Features
   - Recency
   - Frequency
   - Inter-arrival times
   - Access patterns
   ↓
4. Train LightGBM Model
   - 100 trees
   - Learning rate: 0.1
   - Max depth: 6
   ↓
5. Validate on Held-out Data
   - MAE, RMSE, R²
   ↓
6. Save Trained Model
   - models/saved/<dataset>_predictor.pkl
   - models/saved/<dataset>_predictor_meta.json
```

---

## 📊 Example Output

```
============================================================
Training LightGBM on: online-qa
============================================================

1. Loading dataset...
   Loaded 100,000 accesses, 9,847 unique keys
   Dataset type: llm

2. Split data:
   Training: 70,000 accesses
   Validation: 30,000 accesses

3. Extracting features...
   Generated 70,000 training examples

4. Training LightGBM model...
Training LightGBM on 70000 examples...
Training complete

5. Validating on held-out data...

6. Validation Results:
   MAE:  123.45
   RMSE: 234.56
   R²:   0.7654

7. Feature Importance:
   recency             : 1234.56
   frequency           : 987.65
   mean_interval       : 654.32
   access_rate         : 432.10
   recent_trend        : 321.09

8. Model saved to: models/saved/online-qa_predictor.pkl
   Metadata saved to: models/saved/online-qa_predictor_meta.json
```

---

## 🎨 Features Used for Training

### **9 Features Extracted**

1. **Recency**: Time since last access
2. **Frequency**: Total access count
3. **Access Rate**: Recent access frequency
4. **Mean Interval**: Average time between accesses
5. **Std Interval**: Standard deviation of intervals
6. **Min Interval**: Minimum time between accesses
7. **Max Interval**: Maximum time between accesses
8. **Recent Trend**: Trend in recent intervals
9. **Recent Access Count**: Count in recent window

### **Feature Engineering**

```python
from models.predictor import FeatureExtractor

extractor = FeatureExtractor(window_size=100)

# Update with accesses
for key in trace:
    extractor.update(key)

# Extract features for a key
features = extractor.extract_features(key)
# Returns: dict with 9 features
```

---

## 📁 Output Files

### **After Training**

```
models/saved/
├── online-qa_predictor.pkl         # Trained model
├── online-qa_predictor_meta.json   # Metadata
├── aibrix-synthetic_predictor.pkl
├── aibrix-synthetic_predictor_meta.json
└── ...
```

### **Metadata File**

```json
{
  "dataset": "online-qa",
  "num_accesses": 100000,
  "train_samples": 70000,
  "val_metrics": {
    "mae": 123.45,
    "rmse": 234.56,
    "r2": 0.7654,
    "num_predictions": 30000
  },
  "feature_importance": {
    "recency": 1234.56,
    "frequency": 987.65,
    ...
  }
}
```

---

## 🔄 Using Trained Models

### **Load and Use**

```python
from models.lightgbm_predictor import LightGBMPredictor

# Load trained model
predictor = LightGBMPredictor()
predictor.load('models/saved/online-qa_predictor.pkl')

# Make predictions
next_access_time = predictor.predict(key, context=None)
print(f"Predicted next access in: {next_access_time:.0f} steps")
```

### **Use in Experiments**

```python
from algorithms.laru import LARUCache
from models.lightgbm_predictor import LightGBMPredictor

# Load trained predictor
predictor = LightGBMPredictor()
predictor.load('models/saved/online-qa_predictor.pkl')

# Create LARU cache with trained predictor
cache = LARUCache(
    capacity=1000,
    predictor=lambda k, c: predictor.predict(k, c),
    alpha=0.5,
    adaptive=True
)

# Use cache
for key in access_stream:
    hit, value = cache.access(key)
    if not hit:
        cache.insert(key, fetch_from_storage(key))
```

### **Use in Experiment Runner**

```bash
# Train model first
python models/train_predictor.py --dataset online-qa

# Run experiment with trained model
python experiments/run_comparison.py \
    --dataset online-qa \
    --use-lightgbm \
    --output-dir results/with_trained_model
```

---

## 📈 Model Evaluation Metrics

### **MAE (Mean Absolute Error)**

Average absolute difference between predicted and actual next access time.

```
MAE = mean(|predicted - actual|)
```

**Lower is better**. Typical range: 50-500 (depends on trace)

### **RMSE (Root Mean Squared Error)**

Square root of average squared differences.

```
RMSE = sqrt(mean((predicted - actual)²))
```

**Lower is better**. Usually higher than MAE.

### **R² (Coefficient of Determination)**

Proportion of variance explained by the model.

```
R² = 1 - (SS_residual / SS_total)
```

**Range**: -∞ to 1.0  
**Interpretation**:
- 1.0 = Perfect predictions
- 0.8+ = Good
- 0.5-0.8 = Moderate
- <0.5 = Weak
- <0 = Worse than baseline

---

## 🎯 Training Parameters

### **Model Hyperparameters**

```python
predictor = LightGBMPredictor(
    n_estimators=100,      # Number of trees
    learning_rate=0.1,     # Step size
    max_depth=6,           # Tree depth
    num_leaves=31          # Leaves per tree
)
```

### **Tuning Hyperparameters**

```python
# For better accuracy (slower)
predictor = LightGBMPredictor(
    n_estimators=200,      # More trees
    learning_rate=0.05,    # Smaller steps
    max_depth=8,           # Deeper trees
    num_leaves=63          # More leaves
)

# For faster training (less accurate)
predictor = LightGBMPredictor(
    n_estimators=50,       # Fewer trees
    learning_rate=0.2,     # Larger steps
    max_depth=4,           # Shallower
    num_leaves=15          # Fewer leaves
)
```

---

## 🔬 Advanced Training

### **Custom Training Data**

```python
from models.lightgbm_predictor import prepare_training_data_from_trace
from models.lightgbm_predictor import LightGBMPredictor

# Load your trace
trace = [1, 5, 2, 1, 3, 5, 1, ...]

# Prepare training data
training_data = prepare_training_data_from_trace(trace)

# Train
predictor = LightGBMPredictor()
predictor.train(training_data)

# Save
predictor.save('my_custom_predictor.pkl')
```

### **Cross-Validation**

```python
from sklearn.model_selection import cross_val_score
from models.lightgbm_predictor import LightGBMPredictor, prepare_training_data_from_trace

# Prepare data
trace = load_trace('online-qa', 100000)[0]
training_data = prepare_training_data_from_trace(trace)

# Extract X and y
X = [d['features'] for d in training_data]
y = [d['next_access_time'] for d in training_data]

# Cross-validate
predictor = LightGBMPredictor()
scores = cross_val_score(predictor.model, X, y, cv=5, scoring='neg_mean_absolute_error')
print(f"CV MAE: {-scores.mean():.2f} ± {scores.std():.2f}")
```

---

## 🎨 Visualizations

### **Compare Predictors**

```bash
python models/train_predictor.py --dataset online-qa --compare
```

**Output**: `visualizations/online-qa_predictor_comparison.png`

Shows bar chart comparing:
- Simple predictor MAE/RMSE
- LightGBM predictor MAE/RMSE
- Percentage improvement

---

## 🐛 Troubleshooting

### **Issue: "LightGBM not available"**

```bash
# Install LightGBM
conda activate lcr_reproduction
pip install lightgbm
```

### **Issue: Training too slow**

```bash
# Reduce trace size
python models/train_predictor.py --dataset online-qa --num-accesses 50000
```

### **Issue: Memory error**

```bash
# Smaller dataset
python models/train_predictor.py --num-accesses 20000

# Or use simpler model
# Edit model parameters in train_predictor.py
```

### **Issue: Poor accuracy (R² < 0.5)**

Possible causes:
1. **Random access pattern** - Some datasets are hard to predict
2. **Too few training samples** - Increase `--num-accesses`
3. **Bad hyperparameters** - Try tuning n_estimators, learning_rate

---

## 📊 Expected Performance

### **LLM Workloads**

```
Dataset         | MAE   | RMSE  | R²
----------------|-------|-------|------
online-qa       | 100-200| 200-400| 0.6-0.8
aibrix-synth    | 80-150| 180-350| 0.7-0.85
qwen-bailian    | 120-220| 220-420| 0.55-0.75
```

### **DLRM Workloads**

```
Dataset         | MAE   | RMSE  | R²
----------------|-------|-------|------
ad-ctr-user     | 150-300| 300-600| 0.4-0.6
qb-video        | 180-350| 350-700| 0.35-0.55
```

**Note**: DLRM workloads are harder to predict (lower skew).

---

## 🚀 Complete Workflow

```bash
# 1. Set environment
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4 PYTHONNOUSERSITE=1

# 2. Train predictor
python models/train_predictor.py --dataset online-qa

# 3. Verify model saved
ls -lh models/saved/online-qa_predictor.pkl

# 4. Use in experiments
python experiments/run_comparison.py \
    --dataset online-qa \
    --use-lightgbm \
    --output-dir results/with_ml

# 5. Compare results
cat results/with_ml/results.json
```

---

## 📚 See Also

- `models/lightgbm_predictor.py` - Predictor implementation
- `models/predictor.py` - Feature extraction
- `experiments/run_comparison.py` - Using trained models

---

**Start training:**

```bash
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4 PYTHONNOUSERSITE=1
python models/train_predictor.py --dataset online-qa
```

Training takes ~2-5 minutes and gives you a predictor that improves LARU performance! 🚀
