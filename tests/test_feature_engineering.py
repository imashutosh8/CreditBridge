import pytest
import numpy as np
import pandas as pd

from ml.features.feature_engineering import (
    CreditFeaturePipeline,
    compute_payment_punctuality_ratio,
    compute_income_volatility_index,
    compute_transaction_consistency_score,
    compute_recharge_consistency_score,
    compute_business_stability_score,
    compute_transaction_growth_rate,
    compute_average_transaction_value,
    compute_utility_payment_streak,
    compute_financial_activity_score,
    PROTECTED_ATTRIBUTES
)

@pytest.fixture
def sample_df():
    return pd.DataFrame({
        'applicant_id': ['APP_00001', 'APP_00002'],
        'age': [35, 50],
        'gender': ['Female', 'Male'],
        'region': ['Urban', 'Rural'],
        'income_bracket': ['Lower-Middle', 'Low'],
        'monthly_income': [500.0, 150.0],
        'utility_bill_count': [12.0, np.nan],
        'utility_on_time_count': [10.0, np.nan],
        'mobile_recharge_count': [15, 5],
        'recharge_consistency': [0.80, 0.40],
        'monthly_transaction_count': [25, 8],
        'monthly_transaction_volume': [400.0, 100.0],
        'transaction_volatility': [0.20, 0.60],
        'business_months': [24, 0],
        'inventory_purchase_frequency': [4, 0],
        'income_growth': [0.05, -0.10],
        'repayment_history': [0.85, np.nan],
        'target_repayment': [1, 0]
    })

def test_compute_payment_punctuality_ratio(sample_df):
    res = compute_payment_punctuality_ratio(sample_df)
    assert res.iloc[0] == pytest.approx(10.0 / 12.0)
    assert res.iloc[1] == pytest.approx(0.50)  # Missing utility bill count defaults to 0.50

def test_compute_income_volatility_index(sample_df):
    res = compute_income_volatility_index(sample_df)
    assert len(res) == 2
    assert res.iloc[0] > 0
    assert not np.isnan(res.iloc[0])

def test_compute_transaction_consistency_score(sample_df):
    res = compute_transaction_consistency_score(sample_df)
    # APP_1: (0.80 + (1 - 0.20)) / 2 = 0.80
    assert res.iloc[0] == pytest.approx(0.80)
    assert 0.0 <= res.iloc[1] <= 1.0

def test_compute_recharge_consistency_score(sample_df):
    res = compute_recharge_consistency_score(sample_df)
    # APP_1: 15 * 0.80 = 12.0
    assert res.iloc[0] == pytest.approx(12.0)

def test_compute_business_stability_score(sample_df):
    res = compute_business_stability_score(sample_df)
    # APP_2 non-business: log1p(0) * (0 + 1) = 0.0
    assert res.iloc[1] == pytest.approx(0.0)
    assert res.iloc[0] > 0.0

def test_compute_average_transaction_value(sample_df):
    res = compute_average_transaction_value(sample_df)
    # APP_1: 400.0 / 25 = 16.0
    assert res.iloc[0] == pytest.approx(16.0)

def test_credit_feature_pipeline_transformation(sample_df):
    pipeline = CreditFeaturePipeline()
    X_predictive, X_sensitive = pipeline.fit_transform(sample_df)

    # 1. Verify Shapes
    assert X_predictive.shape[0] == 2
    assert X_sensitive.shape[0] == 2

    # 2. Verify No NaNs in Predictive Matrix
    assert X_predictive.isna().sum().sum() == 0

    # 3. Verify Protected Attributes Separation
    for attr in PROTECTED_ATTRIBUTES:
        assert attr not in X_predictive.columns
        assert attr in X_sensitive.columns

    # 4. Verify Imputed Repayment History
    assert X_predictive['repayment_history_missing'].iloc[1] == 1
    assert X_predictive['repayment_history_imputed'].iloc[1] == pytest.approx(0.85)
