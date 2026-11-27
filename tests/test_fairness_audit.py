import os
import pytest
import numpy as np
import pandas as pd
import joblib

from ml.fairness.fairness_audit import (
    CreditFairnessAuditor,
    compute_group_fairness_metrics,
    SENSITIVE_COLUMNS
)

@pytest.fixture
def sample_fairness_data():
    y_true = np.array([1, 1, 0, 1, 0, 1, 0, 0, 1, 1])
    y_pred = np.array([1, 1, 0, 1, 1, 1, 0, 0, 1, 0])
    gender = pd.Series(['Female', 'Female', 'Female', 'Female', 'Female', 'Male', 'Male', 'Male', 'Male', 'Male'], name='gender')
    return y_true, y_pred, gender

def test_compute_group_fairness_metrics(sample_fairness_data):
    y_true, y_pred, gender = sample_fairness_data
    res = compute_group_fairness_metrics(y_true, y_pred, gender)
    
    assert "attribute" in res
    assert "groups" in res
    assert "demographic_parity_difference" in res
    assert "equal_opportunity_difference" in res
    assert "disparate_impact_ratio" in res
    assert "passes_80_rule" in res
    
    assert "Female" in res["groups"]
    assert "Male" in res["groups"]
    
    # Female selection rate: 4/5 = 0.80
    assert res["groups"]["Female"]["selection_rate"] == 0.80
    # Male selection rate: 2/5 = 0.40
    assert res["groups"]["Male"]["selection_rate"] == 0.40
    
    # Demographic parity diff = 0.80 - 0.40 = 0.40
    assert res["demographic_parity_difference"] == 0.40
    # Disparate impact ratio = 0.40 / 0.80 = 0.50 (< 0.80 -> fails 80% rule)
    assert res["disparate_impact_ratio"] == 0.50
    assert res["passes_80_rule"] is False

def test_run_full_audit():
    auditor = CreditFairnessAuditor()
    
    np.random.seed(42)
    n = 100
    y_true = np.random.choice([0, 1], size=n, p=[0.3, 0.7])
    y_pred = np.random.choice([0, 1], size=n, p=[0.25, 0.75])
    
    X_sens = pd.DataFrame({
        'gender': np.random.choice(['Female', 'Male'], size=n),
        'region': np.random.choice(['Urban', 'Rural'], size=n),
        'income_bracket': np.random.choice(['Low', 'Middle'], size=n)
    })
    
    results = auditor.run_full_audit(y_true, y_pred, X_sens)
    
    assert "overall_performance" in results
    assert "attribute_audits" in results
    assert "gender" in results["attribute_audits"]
    assert "region" in results["attribute_audits"]
    assert "income_bracket" in results["attribute_audits"]

def test_threshold_optimizer_execution():
    auditor = CreditFairnessAuditor()
    
    model = joblib.load("ml/models/best_model.joblib")
    pipeline = joblib.load("ml/models/feature_pipeline.joblib")
    
    df = pd.read_csv("data/synthetic_applicants.csv").head(500)
    X_pred, X_sens = pipeline.transform(df)
    y = df['target_repayment'].values
    
    scaler_path = "ml/models/scaler.joblib"
    if os.path.exists(scaler_path) and hasattr(model, 'coef_'):
        scaler = joblib.load(scaler_path)
        X_input = scaler.transform(X_pred)
    else:
        X_input = X_pred
        
    optimizer, y_mitigated, mit_metrics = auditor.apply_threshold_optimizer(
        model=model,
        X_train=X_input,
        y_train=y,
        X_test=X_input,
        y_test=y,
        sensitive_train=X_sens['gender'],
        sensitive_test=X_sens['gender'],
        constraint="equalized_odds"
    )
    
    assert len(y_mitigated) == 500
    assert "demographic_parity_difference" in mit_metrics
