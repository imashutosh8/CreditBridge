import pytest
import pandas as pd
from ml.scoring.scoring import CreditBridgeScoringEngine, ScoringConfig, ACADEMIC_DISCLAIMER

@pytest.fixture
def scoring_engine():
    return CreditBridgeScoringEngine(model_dir="ml/models")

def test_minimum_score_boundary():
    config = ScoringConfig()
    engine = CreditBridgeScoringEngine(config=config)
    
    score = engine.probability_to_score(0.0)
    assert score == 300
    risk_cat, rec = config.get_risk_category_and_recommendation(score)
    assert risk_cat == "High Risk"
    assert rec == "Decline"

def test_maximum_score_boundary():
    config = ScoringConfig()
    engine = CreditBridgeScoringEngine(config=config)
    
    score = engine.probability_to_score(1.0)
    assert score == 900
    risk_cat, rec = config.get_risk_category_and_recommendation(score)
    assert risk_cat == "Low Risk"
    assert rec == "Auto-Approve"

def test_category_boundaries():
    config = ScoringConfig()
    engine = CreditBridgeScoringEngine(config=config)
    
    # Boundary 600 (Prob 0.50) -> Medium Risk
    score_600 = engine.probability_to_score(0.50)
    assert score_600 == 600
    risk_cat_600, _ = config.get_risk_category_and_recommendation(score_600)
    assert risk_cat_600 == "Medium Risk"
    
    # Boundary 750 (Prob 0.75) -> Low Risk
    score_750 = engine.probability_to_score(0.75)
    assert score_750 == 750
    risk_cat_750, _ = config.get_risk_category_and_recommendation(score_750)
    assert risk_cat_750 == "Low Risk"
    
    # Prob 0.49 -> High Risk (<600)
    score_594 = engine.probability_to_score(0.49)
    assert score_594 == 594
    risk_cat_594, _ = config.get_risk_category_and_recommendation(score_594)
    assert risk_cat_594 == "High Risk"

def test_invalid_probability_values():
    config = ScoringConfig()
    engine = CreditBridgeScoringEngine(config=config)
    
    with pytest.raises(ValueError):
        engine.probability_to_score(-0.05)
        
    with pytest.raises(ValueError):
        engine.probability_to_score(1.15)

def test_prediction_formatting_and_disclaimer(scoring_engine):
    sample_applicant = {
        "applicant_id": "APP_TEST_101",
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
    
    result = scoring_engine.score_applicant(sample_applicant)
    
    expected_keys = {
        "applicant_id", "repayment_probability", "creditbridge_score",
        "risk_category", "recommendation", "disclaimer"
    }
    assert set(result.keys()) == expected_keys
    assert result["applicant_id"] == "APP_TEST_101"
    assert 300 <= result["creditbridge_score"] <= 900
    assert 0.0 <= result["repayment_probability"] <= 1.0
    assert result["risk_category"] in {"Low Risk", "Medium Risk", "High Risk"}
    assert result["disclaimer"] == ACADEMIC_DISCLAIMER
    assert "CIBIL" in result["disclaimer"]
    assert "FICO" in result["disclaimer"]
