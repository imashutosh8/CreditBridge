# CreditBridge Feature Engineering Pipeline

This module implements the feature engineering logic for **CreditBridge**. It transforms raw synthetic applicant data into clean, non-biased predictive feature matrices for model training and real-time inference, while isolating protected demographic attributes for Fairlearn auditing.

---

## Protected Demographic Attributes & Fairness Policy

To prevent direct demographic discrimination, protected attributes (`gender`, `age`, `region`, `income_bracket`) are **strictly excluded** from the predictive feature matrix (`X_predictive`).

The `CreditFeaturePipeline` automatically splits transformed input into:
1. `X_predictive`: Clean engineered numerical features consumed by XGBoost / ML models.
2. `X_sensitive`: Demographic metadata preserved solely for Fairlearn bias and demographic parity auditing.

---

## Engineered Features Reference

| # | Feature Name | Mathematical Formula / Derivation | Financial Meaning & Motivation |
|---|---|---|---|
| 1 | `payment_punctuality_ratio` | $\frac{\text{utility\_on\_time\_count}}{\max(\text{utility\_bill\_count}, 1)}$ | Measures utility payment reliability. Rewards consistent bill payers; defaults to 0.50 for unmetered households. |
| 2 | `income_volatility_index` | $\frac{\text{transaction\_volatility}}{\log(\text{monthly\_income} + 1)}$ | Measures transaction volatility scaled against income. High volatility at low income indicates severe default risk. |
| 3 | `transaction_consistency_score` | $\frac{\text{recharge\_consistency} + (1 - \text{volatility})}{2}$ | Composite score [0, 1] evaluating regular digital wallet usage and low volume variance. |
| 4 | `recharge_consistency_score` | $\text{mobile\_recharge\_count} \times \text{recharge\_consistency}$ | Combines airtime top-up frequency with purchase regularity. |
| 5 | `business_stability_score` | $\log(\text{biz\_months} + 1) \times (\text{inventory\_freq} + 1)$ | Evaluates micro-entrepreneur business tenure and active inventory reinvestment. |
| 6 | `transaction_growth_rate` | $\text{income\_growth}$ | Captures 6-month financial trajectory and earnings momentum. |
| 7 | `average_transaction_value` | $\frac{\text{monthly\_transaction\_volume}}{\max(\text{monthly\_transaction\_count}, 1)}$ | Average ticket size per digital transaction. |
| 8 | `utility_payment_streak` | $\text{utility\_on\_time\_count} \times \text{payment\_punctuality\_ratio}$ | Rewards long consecutive streaks of on-time utility payments. |
| 9 | `financial_activity_score` | $\log(\text{volume} + 1) \times \log(\text{count} + 1)$ | Overall digital economic footprint index. |

---

## Additional Predictive Features

- `log_monthly_income`: Logarithm of monthly income ($\log(1 + \text{income})$) to handle skewed heavy-tail distribution.
- `log_transaction_volume`: Logarithm of monthly transaction volume.
- `repayment_history_imputed`: Prior credit history score (imputed with median 0.75 if missing for first-time applicants).
- `repayment_history_missing`: Binary indicator flag ($1 = \text{first-time borrower}$, $0 = \text{existing borrower}$).

---

## Python Usage Example

```python
import pandas as pd
from ml.features.feature_engineering import CreditFeaturePipeline

# Load raw synthetic data
df = pd.read_csv("data/synthetic_applicants.csv")

# Initialize and run pipeline
pipeline = CreditFeaturePipeline()
X_predictive, X_sensitive = pipeline.fit_transform(df)

print("Predictive Matrix Shape:", X_predictive.shape)
print("Sensitive Matrix Shape:", X_sensitive.shape)
```
