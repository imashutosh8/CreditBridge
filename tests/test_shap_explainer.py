import os
import pytest
import pandas as pd
from ml.explainability.shap_explainer import CreditSHAPExplainer, CAUSALITY_DISCLAIMER

@pytest.fixture(scope="module")
def shap_explainer():
    return CreditSHAPExplainer(model_dir="ml/models")

@pytest.fixture
def sample_applicant():
    return {
        "applicant_id": "APP_TEST_SHAP_1",
        "age": 35,
        "gender": "Female",
        "region": "Urban",
        "income_bracket": "Lower-Middle",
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

def test_get_prediction_explanation_structure(shap_explainer, sample_applicant):
    res = shap_explainer.get_prediction_explanation(sample_applicant, top_k=3)
    
    expected_keys = {
        "applicant_id", "creditbridge_score", "repayment_probability",
        "risk_category", "recommendation", "top_positive_factors",
        "top_negative_factors", "feature_contributions", "causality_disclaimer"
    }
    assert set(res.keys()) == expected_keys
    assert res["applicant_id"] == "APP_TEST_SHAP_1"
    assert isinstance(res["top_positive_factors"], list)
    assert isinstance(res["top_negative_factors"], list)
    assert isinstance(res["feature_contributions"], dict)
    assert len(res["feature_contributions"]) > 0

def test_causality_disclaimer(shap_explainer, sample_applicant):
    res = shap_explainer.get_prediction_explanation(sample_applicant)
    assert res["causality_disclaimer"] == CAUSALITY_DISCLAIMER
    assert "causality" in res["causality_disclaimer"].lower()

def test_get_top_features_ranking(shap_explainer, sample_applicant):
    top_feats = shap_explainer.get_top_features(sample_applicant, top_k=5)
    assert len(top_feats) == 5
    for i in range(len(top_feats) - 1):
        assert top_feats[i]["abs_impact"] >= top_feats[i+1]["abs_impact"]

def test_plot_feature_importance_generation(shap_explainer, sample_applicant, tmp_path):
    output_path = str(tmp_path / "test_shap_plot.png")
    generated_path = shap_explainer.plot_feature_importance(sample_applicant, output_path=output_path)
    assert os.path.exists(generated_path)
    assert os.path.getsize(generated_path) > 0
