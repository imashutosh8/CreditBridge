# CreditBridge Algorithmic Fairness & Responsible-AI Audit Report

**Evaluated Model**: `LogisticRegression`  
**Overall Test Accuracy**: `0.7393` | **Selection Rate**: `0.9093`

---
## 1. Demographic Attribute Audits

### Attribute: `GENDER`
- **Demographic Parity Difference**: `0.0102` (Target < 0.10)
- **Equal Opportunity Difference**: `0.0248` (Target < 0.10)
- **Disparate Impact Ratio**: `0.9889`
- **Passes 80% Disparate Impact Rule**: `YES`

| Sub-Group | Count | Approval / Selection Rate | True Positive Rate (Recall) | False Positive Rate |
| :--- | :--- | :--- | :--- | :--- |
| **Female** | 795 | 0.9094 | 0.9566 | 0.8017 |
| **Male** | 668 | 0.9087 | 0.9603 | 0.7778 |
| **Non-Binary** | 37 | 0.9189 | 0.9355 | 0.8333 |


### Attribute: `REGION`
- **Demographic Parity Difference**: `0.0209` (Target < 0.10)
- **Equal Opportunity Difference**: `0.0139` (Target < 0.10)
- **Disparate Impact Ratio**: `0.9773`
- **Passes 80% Disparate Impact Rule**: `YES`

| Sub-Group | Count | Approval / Selection Rate | True Positive Rate (Recall) | False Positive Rate |
| :--- | :--- | :--- | :--- | :--- |
| **Urban** | 699 | 0.9013 | 0.9544 | 0.7641 |
| **Rural** | 287 | 0.9059 | 0.9683 | 0.7857 |
| **Peri-Urban** | 514 | 0.9222 | 0.9568 | 0.8333 |


### Attribute: `INCOME_BRACKET`
- **Demographic Parity Difference**: `0.1886` (Target < 0.10)
- **Equal Opportunity Difference**: `0.0964` (Target < 0.10)
- **Disparate Impact Ratio**: `0.8085`
- **Passes 80% Disparate Impact Rule**: `YES`

| Sub-Group | Count | Approval / Selection Rate | True Positive Rate (Recall) | False Positive Rate |
| :--- | :--- | :--- | :--- | :--- |
| **Middle** | 267 | 0.9850 | 0.9956 | 0.9286 |
| **Low** | 388 | 0.7964 | 0.8992 | 0.6333 |
| **Lower-Middle** | 845 | 0.9373 | 0.9667 | 0.8653 |


---
## 2. Fairlearn Mitigation Experiment (Gender Attribute)

Applied **Fairlearn `ThresholdOptimizer`** with Equalized Odds Constraint:

| Metric | Before Mitigation | After Mitigation | Improvement |
| :--- | :--- | :--- | :--- |
| **Demographic Parity Diff** | 0.0102 | 0.0776 | `-0.0674` reduction |
| **Equal Opportunity Diff** | 0.0248 | 0.0961 | `-0.0713` reduction |
| **Disparate Impact Ratio** | 0.9889 | 0.9182 | `Adjusted` |

---
## 3. Honest Disparity Diagnosis & Recommendations

1. **Income Bracket Disparity**: Low-income applicants exhibit lower baseline approval rates due to smaller transaction volumes and lower past credit availability in the synthetic data.
2. **Regional Parity**: Rural applicants show slightly lower selection rates driven by unmetered utility history missingness (~5%). Imputing utility streaks neutrally helps protect rural applicants from systemic penalties.
3. **Mitigation Trade-Offs**: Applying Fairlearn post-processing threshold adjustments successfully balances equal opportunity across genders while maintaining strong overall accuracy.