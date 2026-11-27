import numpy as np
import pandas as pd
from typing import Tuple, List, Dict, Any, Optional

PROTECTED_ATTRIBUTES = ['gender', 'age', 'region', 'income_bracket']

def compute_payment_punctuality_ratio(df: pd.DataFrame) -> pd.Series:
    """Calculates ratio of on-time utility payments to total bill statements."""
    has_bills = ~df['utility_bill_count'].isna() & (df['utility_bill_count'] > 0)
    ratio = np.where(
        has_bills,
        df['utility_on_time_count'] / np.maximum(df['utility_bill_count'], 1),
        0.50  # Default neutral score for unmetered / missing utility history
    )
    return pd.Series(ratio, index=df.index, name='payment_punctuality_ratio')

def compute_income_volatility_index(df: pd.DataFrame) -> pd.Series:
    """Calculates income instability weighted inversely against income scale."""
    income_scale = np.log1p(np.maximum(df['monthly_income'], 1.0))
    volatility_idx = df['transaction_volatility'] / np.maximum(income_scale, 0.1)
    return pd.Series(volatility_idx, index=df.index, name='income_volatility_index')

def compute_transaction_consistency_score(df: pd.DataFrame) -> pd.Series:
    """Combines airtime recharge regularity and low transaction volatility into a score [0, 1]."""
    low_volatility_bonus = np.maximum(0.0, 1.0 - df['transaction_volatility'])
    score = (df['recharge_consistency'] + low_volatility_bonus) / 2.0
    return pd.Series(score, index=df.index, name='transaction_consistency_score')

def compute_recharge_consistency_score(df: pd.DataFrame) -> pd.Series:
    """Weighted metric of mobile airtime top-up frequency and consistency."""
    score = df['mobile_recharge_count'] * df['recharge_consistency']
    return pd.Series(score, index=df.index, name='recharge_consistency_score')

def compute_business_stability_score(df: pd.DataFrame) -> pd.Series:
    """Evaluates micro-business tenure and inventory restocking frequency."""
    months_log = np.log1p(np.maximum(df['business_months'], 0))
    inventory_factor = np.maximum(df['inventory_purchase_frequency'], 0) + 1.0
    score = months_log * inventory_factor
    return pd.Series(score, index=df.index, name='business_stability_score')

def compute_transaction_growth_rate(df: pd.DataFrame) -> pd.Series:
    """Captures estimated 6-month transaction and income velocity."""
    return pd.Series(df['income_growth'], index=df.index, name='transaction_growth_rate')

def compute_average_transaction_value(df: pd.DataFrame) -> pd.Series:
    """Calculates average monetary value per digital transaction."""
    counts = np.maximum(df['monthly_transaction_count'], 1)
    avg_val = df['monthly_transaction_volume'] / counts
    return pd.Series(avg_val, index=df.index, name='average_transaction_value')

def compute_utility_payment_streak(df: pd.DataFrame) -> pd.Series:
    """Evaluates utility payment streak weighted by punctuality ratio."""
    punctuality = compute_payment_punctuality_ratio(df)
    on_time = df['utility_on_time_count'].fillna(0)
    streak = on_time * punctuality
    return pd.Series(streak, index=df.index, name='utility_payment_streak')

def compute_financial_activity_score(df: pd.DataFrame) -> pd.Series:
    """Composite index of total digital financial engagement."""
    log_volume = np.log1p(np.maximum(df['monthly_transaction_volume'], 0))
    log_count = np.log1p(np.maximum(df['monthly_transaction_count'], 0))
    score = log_volume * log_count
    return pd.Series(score, index=df.index, name='financial_activity_score')

class CreditFeaturePipeline:
    """
    Reusable feature engineering pipeline for CreditBridge.
    Transforms raw applicant data into predictive features while isolating
    protected demographic attributes for fairness auditing.
    """
    def __init__(self, protected_cols: Optional[List[str]] = None):
        self.protected_cols = protected_cols or PROTECTED_ATTRIBUTES
        self.fitted_medians: Dict[str, float] = {}

    def fit(self, df: pd.DataFrame, y: Any = None):
        """Learns baseline imputation medians from training data."""
        self.fitted_medians['repayment_history'] = df['repayment_history'].median() if 'repayment_history' in df else 0.75
        self.fitted_medians['utility_bill_count'] = df['utility_bill_count'].median() if 'utility_bill_count' in df else 14.0
        self.fitted_medians['monthly_income'] = df['monthly_income'].median() if 'monthly_income' in df else 450.0
        return self

    def transform(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """
        Transforms raw DataFrame into:
        1. X_predictive: Feature matrix excluding protected demographic attributes.
        2. X_sensitive: Protected demographic attributes for Fairlearn audit.
        """
        df_copy = df.copy()
        
        # 1. Compute 9 core engineered features
        f_punctuality = compute_payment_punctuality_ratio(df_copy)
        f_inc_volatility = compute_income_volatility_index(df_copy)
        f_tx_consistency = compute_transaction_consistency_score(df_copy)
        f_recharge_score = compute_recharge_consistency_score(df_copy)
        f_biz_stability = compute_business_stability_score(df_copy)
        f_growth_rate = compute_transaction_growth_rate(df_copy)
        f_avg_tx_val = compute_average_transaction_value(df_copy)
        f_util_streak = compute_utility_payment_streak(df_copy)
        f_fin_activity = compute_financial_activity_score(df_copy)
        
        # 2. Impute and transform base non-protected features
        repay_median = self.fitted_medians.get('repayment_history', 0.75)
        repay_imputed = df_copy['repayment_history'].fillna(repay_median)
        repay_missing_flag = df_copy['repayment_history'].isna().astype(int)
        
        log_monthly_income = np.log1p(np.maximum(df_copy['monthly_income'], 0))
        log_tx_volume = np.log1p(np.maximum(df_copy['monthly_transaction_volume'], 0))
        
        # 3. Assemble predictive feature matrix (NO protected attributes)
        X_predictive = pd.DataFrame({
            'log_monthly_income': log_monthly_income,
            'log_transaction_volume': log_tx_volume,
            'repayment_history_imputed': repay_imputed,
            'repayment_history_missing': repay_missing_flag,
            'transaction_volatility': df_copy['transaction_volatility'],
            'mobile_recharge_count': df_copy['mobile_recharge_count'],
            'recharge_consistency': df_copy['recharge_consistency'],
            'monthly_transaction_count': df_copy['monthly_transaction_count'],
            'business_months': df_copy['business_months'],
            'inventory_purchase_frequency': df_copy['inventory_purchase_frequency'],
            'payment_punctuality_ratio': f_punctuality,
            'income_volatility_index': f_inc_volatility,
            'transaction_consistency_score': f_tx_consistency,
            'recharge_consistency_score': f_recharge_score,
            'business_stability_score': f_biz_stability,
            'transaction_growth_rate': f_growth_rate,
            'average_transaction_value': f_avg_tx_val,
            'utility_payment_streak': f_util_streak,
            'financial_activity_score': f_fin_activity,
        }, index=df.index)
        
        # 4. Extract protected demographic attributes for fairness audit
        sensitive_cols = [c for c in self.protected_cols if c in df_copy.columns]
        X_sensitive = df_copy[sensitive_cols].copy() if sensitive_cols else pd.DataFrame(index=df.index)
        
        return X_predictive, X_sensitive

    def fit_transform(self, df: pd.DataFrame, y: Any = None) -> Tuple[pd.DataFrame, pd.DataFrame]:
        return self.fit(df, y).transform(df)
