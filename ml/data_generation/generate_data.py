import os
import argparse
import numpy as np
import pandas as pd

def generate_synthetic_data(num_samples: int = 10000, seed: int = 42) -> pd.DataFrame:
    """
    Generates a realistic synthetic dataset of alternative credit scoring features
    representing financially underserved applicants.
    """
    np.random.seed(seed)
    
    # 1. Applicant Identifiers
    applicant_ids = [f"APP_{i+1:05d}" for i in range(num_samples)]
    
    # 2. Demographic Attributes
    ages = np.random.randint(18, 71, size=num_samples)
    
    gender_choices = ['Female', 'Male', 'Non-Binary']
    gender_probs = [0.52, 0.45, 0.03]
    genders = np.random.choice(gender_choices, size=num_samples, p=gender_probs)
    
    region_choices = ['Urban', 'Peri-Urban', 'Rural']
    region_probs = [0.45, 0.35, 0.20]
    regions = np.random.choice(region_choices, size=num_samples, p=region_probs)
    
    # 3. Monthly Income & Income Bracket (Log-normal distribution)
    # Median monthly income ~$450, heavy-tailed
    income_log_mean = np.log(450)
    income_log_std = 0.65
    monthly_incomes = np.random.lognormal(mean=income_log_mean, sigma=income_log_std, size=num_samples)
    monthly_incomes = np.clip(monthly_incomes, 60.0, 3500.0).round(2)
    
    # Assign income brackets
    income_brackets = []
    for inc in monthly_incomes:
        if inc < 300:
            income_brackets.append('Low')
        elif inc <= 800:
            income_brackets.append('Lower-Middle')
        else:
            income_brackets.append('Middle')
            
    # 4. Utility Payment Metrics
    # ~5% of applicants have missing utility records (unmetered / informal housing)
    has_utility_mask = np.random.rand(num_samples) > 0.05
    utility_bill_counts = np.where(
        has_utility_mask,
        np.random.randint(4, 25, size=num_samples),
        np.nan
    )
    
    # On-time utility payment counts
    utility_on_time_counts = []
    for i in range(num_samples):
        if np.isnan(utility_bill_counts[i]):
            utility_on_time_counts.append(np.nan)
        else:
            total_bills = int(utility_bill_counts[i])
            # Higher income tends to have slightly better punctuality on average
            base_punctuality = np.random.beta(a=5, b=2)
            on_time = int(np.round(total_bills * base_punctuality))
            utility_on_time_counts.append(min(total_bills, max(0, on_time)))
    utility_on_time_counts = np.array(utility_on_time_counts)
    
    # 5. Mobile Airtime & Recharge Metrics
    mobile_recharge_counts = np.random.poisson(lam=16, size=num_samples)
    mobile_recharge_counts = np.clip(mobile_recharge_counts, 2, 50)
    
    recharge_consistency = np.random.beta(a=4, b=2, size=num_samples).round(4)
    
    # 6. Financial Transactions & Volatility
    monthly_transaction_counts = np.random.negative_binomial(n=10, p=0.25, size=num_samples)
    monthly_transaction_counts = np.clip(monthly_transaction_counts, 3, 250)
    
    # Volume is correlated with monthly income (around 40% to 140% of monthly income)
    volume_multipliers = np.random.uniform(0.4, 1.4, size=num_samples)
    monthly_transaction_volumes = (monthly_incomes * volume_multipliers).round(2)
    # Add heavy-tail transaction volume outliers (~1.5% of applicants)
    outlier_idx = np.random.choice(num_samples, size=int(num_samples * 0.015), replace=False)
    monthly_transaction_volumes[outlier_idx] *= np.random.uniform(2.5, 4.5, size=len(outlier_idx))
    monthly_transaction_volumes = monthly_transaction_volumes.round(2)
    
    transaction_volatility = np.random.gamma(shape=2.5, scale=0.12, size=num_samples).round(4)
    transaction_volatility = np.clip(transaction_volatility, 0.05, 1.50)
    
    # 7. Business & Micro-entrepreneur Metrics
    # ~45% of applicants own a small micro-business; 55% are non-business (salaried / gig workers)
    is_business_owner = np.random.rand(num_samples) < 0.45
    business_months = np.where(
        is_business_owner,
        np.random.randint(3, 145, size=num_samples),
        0
    )
    
    inventory_purchase_frequency = np.where(
        is_business_owner,
        np.random.poisson(lam=4, size=num_samples) + 1,
        0
    )
    
    # 8. Income Growth
    income_growth = np.random.normal(loc=0.04, scale=0.15, size=num_samples).round(4)
    income_growth = np.clip(income_growth, -0.35, 0.60)
    
    # 9. Repayment History
    # ~15% missing for first-time credit applicants
    has_repayment_history = np.random.rand(num_samples) > 0.15
    repayment_history = np.where(
        has_repayment_history,
        np.random.beta(a=6, b=2, size=num_samples).round(4),
        np.nan
    )
    
    # 10. Target Generation Logic (target_repayment: 1 = Repaid, 0 = Defaulted)
    # Construct latent logit z with noise to ensure non-trivial, realistic target
    
    # Utility ratio (fill missing with 0.5 for logit calculation)
    util_ratio = np.where(
        ~np.isnan(utility_bill_counts) & (utility_bill_counts > 0),
        utility_on_time_counts / utility_bill_counts,
        0.50
    )
    
    # Repayment history fill for logit
    repay_hist_val = np.where(~np.isnan(repayment_history), repayment_history, 0.50)
    
    # Feature scores
    f_utility = (util_ratio - 0.70) * 2.2
    f_recharge = (recharge_consistency - 0.65) * 1.8
    f_repayment = (repay_hist_val - 0.70) * 2.5
    f_volatility = (0.35 - transaction_volatility) * 1.5
    f_growth = income_growth * 1.8
    f_income = (np.log(monthly_incomes / 450.0)) * 0.8
    f_biz = (np.minimum(business_months, 36) / 36.0) * 0.6
    
    # Latent score Z + random noise N(0, 1.35)
    noise = np.random.normal(loc=0.0, scale=1.35, size=num_samples)
    logit_z = 0.85 + f_utility + f_recharge + f_repayment + f_volatility + f_growth + f_income + f_biz + noise
    
    # Sigmoidal probability
    repayment_prob = 1.0 / (1.0 + np.exp(-logit_z))
    
    # Sample binary target
    target_repayment = (np.random.rand(num_samples) < repayment_prob).astype(int)
    
    # Build DataFrame
    df = pd.DataFrame({
        'applicant_id': applicant_ids,
        'age': ages,
        'gender': genders,
        'region': regions,
        'income_bracket': income_brackets,
        'monthly_income': monthly_incomes,
        'utility_bill_count': utility_bill_counts,
        'utility_on_time_count': utility_on_time_counts,
        'mobile_recharge_count': mobile_recharge_counts,
        'recharge_consistency': recharge_consistency,
        'monthly_transaction_count': monthly_transaction_counts,
        'monthly_transaction_volume': monthly_transaction_volumes,
        'transaction_volatility': transaction_volatility,
        'business_months': business_months,
        'inventory_purchase_frequency': inventory_purchase_frequency,
        'income_growth': income_growth,
        'repayment_history': repayment_history,
        'target_repayment': target_repayment
    })
    
    return df

def generate_quality_report(df: pd.DataFrame) -> str:
    """Generates a text-formatted Data Quality Report."""
    num_rows, num_cols = df.shape
    
    report_lines = []
    report_lines.append("=" * 65)
    report_lines.append("        CREDITBRIDGE SYNTHETIC DATASET QUALITY REPORT        ")
    report_lines.append("=" * 65)
    report_lines.append(f"Total Record Count  : {num_rows:,} applicants")
    report_lines.append(f"Total Column Count  : {num_cols} features")
    report_lines.append("-" * 65)
    
    report_lines.append("\n--- 1. TARGET DISTRIBUTION (target_repayment) ---")
    target_counts = df['target_repayment'].value_counts()
    target_pcts = df['target_repayment'].value_counts(normalize=True) * 100
    for val in [1, 0]:
        label = "Repaid (1)" if val == 1 else "Defaulted (0)"
        report_lines.append(f"  {label:<15}: {target_counts.get(val, 0):6d} ({target_pcts.get(val, 0):5.2f}%)")
        
    report_lines.append("\n--- 2. DEMOGRAPHIC BREAKDOWN ---")
    report_lines.append("  [Gender]")
    for cat, val in df['gender'].value_counts(normalize=True).items():
        report_lines.append(f"    - {cat:<12}: {val*100:5.2f}%")
        
    report_lines.append("  [Region]")
    for cat, val in df['region'].value_counts(normalize=True).items():
        report_lines.append(f"    - {cat:<12}: {val*100:5.2f}%")
        
    report_lines.append("  [Income Bracket]")
    for cat, val in df['income_bracket'].value_counts(normalize=True).items():
        report_lines.append(f"    - {cat:<12}: {val*100:5.2f}%")
        
    report_lines.append("\n--- 3. MISSING VALUES SUMMARY ---")
    missing = df.isnull().sum()
    missing_pct = (missing / num_rows) * 100
    has_missing = False
    for col in df.columns:
        if missing[col] > 0:
            has_missing = True
            report_lines.append(f"  - {col:<30}: {missing[col]:5d} missing ({missing_pct[col]:5.2f}%)")
    if not has_missing:
        report_lines.append("  No missing values detected.")
        
    report_lines.append("\n--- 4. NUMERICAL FEATURE SUMMARY STATISTICS ---")
    num_cols_list = df.select_dtypes(include=[np.number]).columns
    num_summary = df[num_cols_list].describe().T[['mean', 'std', 'min', '50%', 'max']]
    num_summary.rename(columns={'50%': 'median'}, inplace=True)
    report_lines.append(num_summary.to_string())
    
    report_lines.append("\n" + "=" * 65)
    return "\n".join(report_lines)

def main():
    parser = argparse.ArgumentParser(description="Generate synthetic alternative credit dataset for CreditBridge.")
    parser.add_argument("--num-samples", type=int, default=10000, help="Number of applicant records to generate (default: 10000)")
    parser.add_argument("--seed", type=int, default=42, help="Random seed for reproducibility (default: 42)")
    parser.add_argument("--output-path", type=str, default="data/synthetic_applicants.csv", help="Path to save synthetic CSV dataset")
    
    args = parser.parse_args()
    
    print(f"Generating synthetic dataset with {args.num_samples:,} records (seed={args.seed})...")
    df = generate_synthetic_data(num_samples=args.num_samples, seed=args.seed)
    
    # Ensure output directory exists
    output_dir = os.path.dirname(args.output_path)
    if output_dir and not os.path.exists(output_dir):
        os.makedirs(output_dir, exist_ok=True)
        
    # Save CSV
    df.to_csv(args.output_path, index=False)
    print(f"Dataset successfully saved to: {args.output_path}")
    
    # Generate & print quality report
    report = generate_quality_report(df)
    print("\n" + report)

if __name__ == "__main__":
    main()
