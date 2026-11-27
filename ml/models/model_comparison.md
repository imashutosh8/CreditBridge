# CreditBridge Model Evaluation & Comparison Report

## Test Set Performance Summary

| Model | Accuracy | Precision | Recall | F1-Score | ROC-AUC |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Logistic Regression** | 0.7393 | 0.7463 | 0.9577 | 0.8389 | **0.7176** |
| **Random Forest** | 0.7320 | 0.7336 | 0.9765 | 0.8378 | **0.7002** |
| **XGBoost** | 0.7240 | 0.7374 | 0.9483 | 0.8296 | **0.6923** |

## Confusion Matrices

### Logistic Regression
- True Negatives (Defaulted correctly): `91`
- False Positives (Incorrectly Approved): `346`
- False Negatives (Incorrectly Denied): `45`
- True Positives (Repaid correctly): `1018`

### Random Forest
- True Negatives (Defaulted correctly): `60`
- False Positives (Incorrectly Approved): `377`
- False Negatives (Incorrectly Denied): `25`
- True Positives (Repaid correctly): `1038`

### XGBoost
- True Negatives (Defaulted correctly): `78`
- False Positives (Incorrectly Approved): `359`
- False Negatives (Incorrectly Denied): `55`
- True Positives (Repaid correctly): `1008`
