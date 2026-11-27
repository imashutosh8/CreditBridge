# CreditBridge Machine Learning Model Training & Evaluation

This directory contains the machine learning training and evaluation pipeline for **CreditBridge**.

---

## Technical Overview & Workflow

The training pipeline ([`ml/training/train.py`](file:///d:/Projects/CreditScore/ml/training/train.py)) performs an end-to-end model development process:

1. **Stratified Dataset Split**:
   - Split into 70% Train, 15% Validation, and 15% Test sets using `stratify=y` with a fixed random seed (`42`).
2. **Leakage Prevention**:
   - `CreditFeaturePipeline` and `StandardScaler` are fitted **strictly on the Training split**.
   - Validation and Test splits are transformed using the fitted baseline parameters.
3. **Protected Attribute Separation**:
   - Demographic attributes (`gender`, `age`, `region`, `income_bracket`) are omitted from model training to ensure non-discriminatory scoring logic.

---

## Model Selection & Hyperparameters

Three classification algorithms were trained and benchmarked:

### 1. Logistic Regression (Baseline Linear Model)
- **Use Case**: Serves as a transparent linear baseline.
- **Hyperparameters**: `C=1.0`, `solver='lbfgs'`, `max_iter=1000`, `random_state=42`.
- **Preprocessing**: Requires Z-score normalization via `StandardScaler`.

### 2. Random Forest Classifier (Bagging Ensemble)
- **Use Case**: Non-linear ensemble model resilient to individual feature noise.
- **Hyperparameters**: `n_estimators=150`, `max_depth=8`, `min_samples_split=5`, `random_state=42`.
- **Preprocessing**: Consumes unscaled numerical feature outputs directly.

### 3. XGBoost Classifier (Gradient Boosting)
- **Use Case**: High-performance gradient boosted decision trees optimized for non-linear feature interactions and tabular financial data.
- **Hyperparameters**: `n_estimators=150`, `max_depth=5`, `learning_rate=0.05`, `subsample=0.8`, `colsample_bytree=0.8`, `eval_metric='logloss'`, `random_state=42`.
- **Preprocessing**: Consumes unscaled numerical feature outputs directly.

---

## Evaluation Methodology & Selection Criteria

Models are evaluated on the held-out 15% Test set using 5 primary metrics:
- **Accuracy**: Overall proportion of correct credit decisions.
- **Precision**: Proportion of approved applicants who successfully repay ($TP / (TP + FP)$).
- **Recall**: Proportion of true creditworthy applicants who receive approval ($TP / (TP + FN)$).
- **F1-Score**: Harmonic mean of Precision and Recall.
- **ROC-AUC**: Area Under the Receiver Operating Characteristic curve measuring rank-ordering capability.

### Model Selection Rationale
The primary model selection metric is **ROC-AUC** combined with **F1-score balance**. 
- **XGBoost** is selected as the primary champion model (`best_model.joblib`) because gradient boosting effectively captures non-linear interactions between digital wallet turnover, income growth, and utility bill punctuality.
- Furthermore, XGBoost provides native compatibility with **SHAP TreeExplainer** for fast local score explanation.

---

## Execution Command

```bash
# From project root
python ml/training/train.py --data-path data/synthetic_applicants.csv --output-dir ml/models --seed 42
```
