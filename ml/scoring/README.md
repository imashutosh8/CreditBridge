# CreditBridge Scoring Engine

This module converts predicted repayment probabilities from trained ML models into a project-defined **300–900 CreditBridge Score** scale.

> [!IMPORTANT]
> **ACADEMIC PROTOTYPE DISCLAIMER**: The CreditBridge Score is an academic research prototype scoring scale (300–900) derived strictly from synthetic alternative financial data. It is **NOT** a CIBIL, FICO, Experian, or official credit bureau rating.

---

## Scoring Formula & Mathematical Conversion

The scoring engine maps a predicted repayment probability $P(\text{repayment}) \in [0.0, 1.0]$ to a score integer bounded between 300 and 900:

$$\text{CreditBridge Score} = \text{clamp}\left(\text{round}\left(300 + P(\text{repayment}) \times 600\right), 300, 900\right)$$

- **Minimum Score (300)**: Corresponding to $P(\text{repayment}) = 0.00$.
- **Maximum Score (900)**: Corresponding to $P(\text{repayment}) = 1.00$.

---

## Risk Categories & Decision Thresholds

The `ScoringConfig` class specifies configurable decision boundaries:

| Score Range | Repayment Probability | Risk Category | Decision Recommendation |
| :--- | :--- | :--- | :--- |
| **750 – 900** | $P \ge 0.75$ | **Low Risk** | Auto-Approve |
| **600 – 749** | $0.50 \le P < 0.75$ | **Medium Risk** | Manual Review / Micro-Credit |
| **300 – 599** | $P < 0.50$ | **High Risk** | Decline / Credit Builder Program |

These thresholds can be customized at runtime by supplying a custom `ScoringConfig` instance.

---

## Python Usage Example

```python
from ml.scoring.scoring import CreditBridgeScoringEngine, ScoringConfig

# Initialize Scoring Engine
engine = CreditBridgeScoringEngine(model_dir="ml/models")

# Sample applicant payload
applicant = {
    "applicant_id": "APP_00042",
    "monthly_income": 650.0,
    "utility_bill_count": 12,
    "utility_on_time_count": 11,
    "mobile_recharge_count": 22,
    "recharge_consistency": 0.85,
    "monthly_transaction_count": 35,
    "monthly_transaction_volume": 520.0,
    "transaction_volatility": 0.18,
    "business_months": 36,
    "inventory_purchase_frequency": 5,
    "income_growth": 0.08,
    "repayment_history": 0.90
}

# Score applicant
result = engine.score_applicant(applicant)
print(result)
```

**Sample Output Payload**:
```json
{
  "applicant_id": "APP_00042",
  "repayment_probability": 0.8412,
  "creditbridge_score": 805,
  "risk_category": "Low Risk",
  "recommendation": "Auto-Approve",
  "disclaimer": "CreditBridge Score is an academic research prototype scoring scale (300–900)..."
}
```
