# CreditBridge Fairness & Responsible-AI Evaluation

This directory implements algorithmic fairness auditing and bias mitigation for **CreditBridge** using Fairlearn and scikit-learn metrics.

> [!IMPORTANT]
> **HONEST AUDIT POLICY**: Unfavorable fairness metrics, demographic disparity ratios, or disparate impact outcomes are **never hidden, suppressed, or modified**. Transparent reporting of demographic performance disparities is vital for responsible AI governance in financial inclusion.

---

## Protected Demographic Attributes

The following protected attributes are evaluated:
1. `gender`: Female, Male, Non-Binary
2. `region`: Urban, Peri-Urban, Rural
3. `income_bracket`: Low (<$300), Lower-Middle ($300-$800), Middle (>$800)

---

## Core Fairness Metrics Reference

| Metric Name | Mathematical Definition | Financial & Responsible-AI Meaning | Target Threshold |
| :--- | :--- | :--- | :--- |
| **Selection / Approval Rate ($SR$)** | $P(\hat{Y} = 1 \mid A = a)$ | Proportion of a demographic group granted credit approval. | Baseline comparison |
| **True Positive Rate ($TPR$ / Recall)** | $P(\hat{Y} = 1 \mid Y = 1, A = a)$ | Proportion of truly creditworthy applicants in group $a$ correctly approved. | High & balanced across groups |
| **False Positive Rate ($FPR$)** | $P(\hat{Y} = 1 \mid Y = 0, A = a)$ | Proportion of defaulting applicants in group $a$ incorrectly approved. | Low & balanced across groups |
| **Demographic Parity Difference ($\Delta_{DP}$)** | $\max_{a,b} \lvert SR(a) - SR(b) \rvert$ | Maximum gap in credit selection rates between any two groups. | $< 0.10$ (10 percentage pts) |
| **Equal Opportunity Difference ($\Delta_{EO}$)** | $\max_{a,b} \lvert TPR(a) - TPR(b) \rvert$ | Maximum gap in creditworthy approval rates (recall gap). | $< 0.10$ (10 percentage pts) |
| **Disparate Impact Ratio ($DI$)** | $\frac{\min_a SR(a)}{\max_a SR(a)}$ | Relative selection rate of lowest-approved group compared to highest. | $\ge 0.80$ (The US EEOC 80% / 4/5ths Rule) |

---

## Limitations of Fairness Metrics & The Impossibility Theorem

1. **Trade-offs Between Metrics**: According to Kleinberg's *Impossibility Theorem of Fairness*, it is mathematically impossible to simultaneously satisfy **Demographic Parity**, **Equal Opportunity**, and **Predictive Parity** if the underlying baseline repayment rates ($P(Y=1 \mid A)$) differ across demographic groups.
2. **Statistical vs. Causal Disparities**: Observed differences in approval rates between rural and urban applicants often reflect proxy correlations (e.g. lower average transaction volume or utility metering infrastructure in rural zones) rather than direct model discrimination.

---

## Mitigation Approaches

1. **Pre-Processing**: Re-weighting sample training instances to balance group representations.
2. **Post-Processing (`ThresholdOptimizer`)**: Fairlearn's `ThresholdOptimizer` adjusts decision probabilities per demographic group to enforce Equal Opportunity or Demographic Parity constraints.

---

## Execution Command

To run the complete fairness audit and mitigation experiment:

```bash
# From project root
python ml/fairness/demo_fairness.py
```
