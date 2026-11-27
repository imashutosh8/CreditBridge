import os
import joblib
import pytest
import numpy as np
import pandas as pd

from ml.training.train import train_and_evaluate_models

@pytest.fixture(scope="module")
def train_models_fixture(tmp_path_factory):
    output_dir = str(tmp_path_factory.mktemp("models"))
    data_path = "data/synthetic_applicants.csv"
    
    # Run training pipeline
    train_and_evaluate_models(data_path=data_path, output_dir=output_dir, seed=42)
    return output_dir

def test_model_artifacts_created(train_models_fixture):
    output_dir = train_models_fixture
    expected_files = [
        "feature_pipeline.joblib",
        "scaler.joblib",
        "logistic_regression.joblib",
        "random_forest.joblib",
        "xgboost.joblib",
        "best_model.joblib",
        "model_metrics.json",
        "model_comparison.md"
    ]
    for filename in expected_files:
        filepath = os.path.join(output_dir, filename)
        assert os.path.exists(filepath), f"Expected artifact {filename} was not created."

def test_best_model_loading_and_prediction(train_models_fixture):
    output_dir = train_models_fixture
    best_model_path = os.path.join(output_dir, "best_model.joblib")
    feature_pipeline_path = os.path.join(output_dir, "feature_pipeline.joblib")
    
    # Load artifacts
    model = joblib.load(best_model_path)
    pipeline = joblib.load(feature_pipeline_path)
    
    # Create sample raw input
    sample_df = pd.DataFrame({
        'applicant_id': ['APP_TEST1', 'APP_TEST2'],
        'age': [30, 45],
        'gender': ['Female', 'Male'],
        'region': ['Urban', 'Rural'],
        'income_bracket': ['Lower-Middle', 'Low'],
        'monthly_income': [600.0, 200.0],
        'utility_bill_count': [12.0, 6.0],
        'utility_on_time_count': [11.0, 3.0],
        'mobile_recharge_count': [20, 8],
        'recharge_consistency': [0.85, 0.40],
        'monthly_transaction_count': [35, 10],
        'monthly_transaction_volume': [550.0, 150.0],
        'transaction_volatility': [0.15, 0.55],
        'business_months': [36, 0],
        'inventory_purchase_frequency': [5, 0],
        'income_growth': [0.08, -0.05],
        'repayment_history': [0.90, 0.45]
    })
    
    # Transform via pipeline
    X_pred, _ = pipeline.transform(sample_df)
    
    # Test Prediction
    preds = model.predict(X_pred)
    assert len(preds) == 2
    assert set(preds).issubset({0, 1})

def test_prediction_probabilities_validity(train_models_fixture):
    output_dir = train_models_fixture
    best_model_path = os.path.join(output_dir, "best_model.joblib")
    feature_pipeline_path = os.path.join(output_dir, "feature_pipeline.joblib")
    
    model = joblib.load(best_model_path)
    pipeline = joblib.load(feature_pipeline_path)
    
    sample_df = pd.DataFrame({
        'applicant_id': ['APP_TEST1'],
        'age': [30],
        'gender': ['Female'],
        'region': ['Urban'],
        'income_bracket': ['Lower-Middle'],
        'monthly_income': [600.0],
        'utility_bill_count': [12.0],
        'utility_on_time_count': [11.0],
        'mobile_recharge_count': [20],
        'recharge_consistency': [0.85],
        'monthly_transaction_count': [35],
        'monthly_transaction_volume': [550.0],
        'transaction_volatility': [0.15],
        'business_months': [36],
        'inventory_purchase_frequency': [5],
        'income_growth': [0.08],
        'repayment_history': [0.90]
    })
    
    X_pred, _ = pipeline.transform(sample_df)
    probs = model.predict_proba(X_pred)
    
    assert probs.shape == (1, 2)
    assert 0.0 <= probs[0, 0] <= 1.0
    assert 0.0 <= probs[0, 1] <= 1.0
    assert pytest.approx(probs[0, 0] + probs[0, 1]) == 1.0
