# CreditBridge Explainable AI (SHAP) Module

This module provides model-agnostic and linear/tree-optimized SHAP (SHapley Additive exPlanations) score attributions for **CreditBridge**.

> [!CAUTION]
> **CRITICAL LIMITATION & CAUSALITY DISCLAIMER**:  
> SHAP feature attributions measure statistical model contributions toward the predicted score based on cooperative game theory. **SHAP values reflect correlation within the synthetic dataset, NOT direct physical causality.**  
> A positive feature contribution (e.g. `utility_payment_streak`) means that the model observed this behavior as associated with higher repayment probability. It does **not** guarantee that altering this single factor in isolation will automatically lower an applicant's real-world financial risk.

---

## Technical Overview & How SHAP Works

SHAP calculates local Shapley values $\phi_i$ for each feature $x_i$, decomposing the applicant's prediction into additive feature contributions relative to the baseline expected value $\mathbb{E}[f(X)]$:

$$f(x) = \mathbb{E}[f(X)] + \sum_{i=1}^{M} \phi_i$$

- **Positive SHAP Value ($\phi_i > 0$)**: Feature pushes prediction higher (increases repayment probability / score).
- **Negative SHAP Value ($\phi_i < 0$)**: Feature pushes prediction lower (increases default risk / decreases score).

---

## Human-Readable Feature Descriptions

To make model decisions understandable to non-technical users and applicants, internal feature names are mapped to natural language explanations:

| Internal Feature | Human-Readable Description (Positive / Negative) |
| :--- | :--- |
| `payment_punctuality_ratio` | "Strong on-time utility payment record" / "Irregular or late utility bill payments" |
| `repayment_history_imputed` | "Solid past credit repayment history" / "Lower past micro-credit repayment score" |
| `transaction_consistency_score` | "Consistent digital transaction history" / "Inconsistent digital wallet activity" |
| `business_stability_score` | "Established business tenure & inventory activity" / "Short business tenure or low inventory activity" |
| `income_volatility_index` | "Stable cash flow relative to earnings" / "High income volatility relative to earnings" |
| `transaction_growth_rate` | "Positive 6-month income growth" / "Declining or negative income trajectory" |
| `financial_activity_score` | "Strong overall digital financial activity" / "Limited overall digital wallet activity" |

---

## Core API Functions

### 1. `get_prediction_explanation(applicant, top_k=3)`
Generates structured JSON payload containing:
- `creditbridge_score` & `repayment_probability`
- `top_positive_factors`: Natural language list of top positive score drivers with estimated score point impact.
- `top_negative_factors`: Natural language list of top negative score drivers.
- `feature_contributions`: Raw numerical SHAP values dictionary.
- `causality_disclaimer`: Mandatory disclaimer statement.

### 2. `get_top_features(applicant, top_k=5)`
Returns top $K$ features sorted by absolute SHAP impact $|\phi_i|$.

---

## Python Usage Example

```python
from ml.explainability.shap_explainer import CreditSHAPExplainer

# Initialize SHAP explainer
explainer = CreditSHAPExplainer(model_dir="ml/models")

# Sample applicant
applicant = {
    "applicant_id": "APP_00001",
    "monthly_income": 460.0,
    "utility_bill_count": 14,
    "utility_on_time_count": 11,
    "mobile_recharge_count": 16,
    "recharge_consistency": 0.68,
    "monthly_transaction_count": 29,
    "monthly_transaction_volume": 395.0,
    "transaction_volatility": 0.26,
    "business_months": 0,
    "inventory_purchase_frequency": 0,
    "income_growth": 0.04,
    "repayment_history": 0.8958
}

# Generate human-readable explanation
explanation = explainer.get_prediction_explanation(applicant, top_k=3)
print(explanation)
```
