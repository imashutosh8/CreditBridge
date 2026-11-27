# CreditBridge Synthetic Data Generation

> **Academic Research Prototype Dataset**  
> *Generated using numpy and pandas with controlled non-separable noise*

This directory contains the synthetic dataset generation pipeline for **CreditBridge**. It simulates realistic alternative financial behavioral profiles for unbanked and underbanked credit applicants.

---

## Technical Overview & How Data Is Generated

The dataset generator (`generate_data.py`) creates synthetic records combining demographic profiles, non-traditional financial transactions, utility payment discipline, micro-business metrics, and past credit repayment scores.

### Command to Regenerate Dataset

To generate or re-seed the dataset (10,000 applicants saved to `data/synthetic_applicants.csv`):

```bash
# From project root directory
python ml/data_generation/generate_data.py --num-samples 10000 --seed 42
```

Command-line Arguments:
- `--num-samples`: Number of synthetic applicant rows to generate (Default: `10000`).
- `--seed`: Random seed for strict reproducibility (Default: `42`).
- `--output-path`: Target output file path (Default: `data/synthetic_applicants.csv`).

---

## Schema & Feature Distributions

The dataset consists of **18 features**:

| Column Name | Type | Distribution / Range | Description & Notes |
| :--- | :--- | :--- | :--- |
| `applicant_id` | String | `APP_00001` - `APP_10000` | Unique applicant identifier. |
| `age` | Integer | Uniform[18, 70] | Applicant age in years. |
| `gender` | Category | Female (52%), Male (45%), Non-Binary (3%) | Self-reported gender (used for Fairlearn audit). |
| `region` | Category | Urban (45%), Peri-Urban (35%), Rural (20%) | Geographic residence region. |
| `income_bracket` | Category | Low (<$300), Lower-Middle ($300-$800), Middle (>$800) | Binned monthly income level. |
| `monthly_income` | Float | Log-Normal(mean=log(450), std=0.65) | Monthly income in USD ($60 to $3,500). Heavy-tailed. |
| `utility_bill_count` | Float/Int | Discrete[4, 24] | Tracked utility bill statements over 2 years (~5% NaN). |
| `utility_on_time_count` | Float/Int | Conditional Beta[5, 2] | On-time utility bill payments (~5% NaN). |
| `mobile_recharge_count` | Integer | Poisson(16), clipped [2, 50] | Monthly airtime top-up frequency. |
| `recharge_consistency` | Float | Beta(a=4, b=2), [0.00, 1.00] | Airtime purchase regularity index. |
| `monthly_transaction_count` | Integer | NegBinomial(n=10, p=0.25), [3, 250] | Monthly digital transaction frequency. |
| `monthly_transaction_volume` | Float | Income-correlated + Log-normal outliers | Total monthly mobile money / bank transfer volume ($20 to $5,000+). |
| `transaction_volatility` | Float | Gamma(shape=2.5, scale=0.12), [0.05, 1.50] | Coefficient of variation in monthly transaction volume. |
| `business_months` | Integer | Zero-inflated Uniform[3, 144] | Micro-business tenure (~55% zero for non-entrepreneurs). |
| `inventory_purchase_frequency` | Integer | Zero-inflated Poisson(4) | Monthly restocking transactions for micro-entrepreneurs. |
| `income_growth` | Float | Normal(mean=0.04, std=0.15), [-0.35, +0.60] | Estimated 6-month income growth percentage. |
| `repayment_history` | Float | Beta(a=6, b=2), [0.00, 1.00] | Score of past micro-credit repayment (~15% NaN for first-timers). |
| `target_repayment` | Integer | Binary: 1 (Repaid), 0 (Defaulted) | Credit repayment outcome label (~75% repaid, ~25% defaulted). |

---

## Target Generation Logic

To ensure the credit scoring model is realistic and **not trivially predictable**, the target variable `target_repayment` is generated using a latent logistic formulation with additive Gaussian noise $\epsilon \sim \mathcal{N}(0, 1.35^2)$:

1. **Feature Punctuality Component**:
   $$S_{\text{punctual}} = (\text{utility\_ratio} - 0.70) \times 2.2 + (\text{recharge\_consistency} - 0.65) \times 1.8$$

2. **Stability & Growth Component**:
   $$S_{\text{stability}} = (\text{repayment\_history} - 0.70) \times 2.5 + \text{income\_growth} \times 1.8 - \text{volatility} \times 1.5$$

3. **Combined Latent Logit**:
   $$z = 0.85 + S_{\text{punctual}} + S_{\text{stability}} + 0.8 \times \log\left(\frac{\text{monthly\_income}}{450}\right) + 0.6 \times \text{biz\_tenure\_norm} + \epsilon$$

4. **Repayment Probability & Bernoulli Trial**:
   $$P(\text{repayment} = 1) = \frac{1}{1 + e^{-z}}$$
   $$y_i \sim \text{Bernoulli}(P(\text{repayment} = 1))$$

This guarantees a realistic repayment outcome distribution (~75% Success / 25% Default) with overlapping feature distributions (achievable model ROC-AUC ~0.78 - 0.84).

---

## Assumptions & Limitations

1. **Synthetic Nature**: All records are randomly generated for academic prototyping and algorithm benchmarking.
2. **Missing Value Imperfections**:
   - `utility_bill_count` and `utility_on_time_count` have ~5% missing values representing informal or unmetered housing setups.
   - `repayment_history` has ~15% missing values representing first-time credit applicants without prior loan history.
3. **Controlled Noise**: Unobserved macro-economic shocks (medical emergencies, localized crop failures) are modeled via additive Gaussian logit noise.
