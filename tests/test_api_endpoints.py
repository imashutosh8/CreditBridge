import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import pytest
from fastapi.testclient import TestClient
from backend.app.main import app

client = TestClient(app)

def test_api_health_endpoint():
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "CreditBridge" in data["service"]

def test_get_applicants_list():
    response = client.get("/api/applicants?page=1&limit=5")
    assert response.status_code == 200
    data = response.json()
    assert "total" in data
    assert data["total"] >= 10000
    assert len(data["applicants"]) == 5

def test_get_single_applicant_success():
    response = client.get("/api/applicants/APP_00001")
    assert response.status_code == 200
    data = response.json()
    assert data["applicant_id"] == "APP_00001"
    assert "monthly_income" in data

def test_get_single_applicant_not_found():
    response = client.get("/api/applicants/APP_INVALID_999999")
    assert response.status_code == 404
    data = response.json()
    assert "not found" in data["detail"].lower()

def test_post_score_endpoint():
    payload = {
        "applicant_id": "APP_API_TEST",
        "age": 30,
        "gender": "Female",
        "region": "Urban",
        "income_bracket": "Lower-Middle",
        "monthly_income": 600.0,
        "utility_bill_count": 12,
        "utility_on_time_count": 11,
        "mobile_recharge_count": 20,
        "recharge_consistency": 0.85,
        "monthly_transaction_count": 35,
        "monthly_transaction_volume": 550.0,
        "transaction_volatility": 0.15,
        "business_months": 36,
        "inventory_purchase_frequency": 5,
        "income_growth": 0.08,
        "repayment_history": 0.90
    }
    response = client.post("/api/score", json=payload)
    assert response.status_code == 200
    data = response.json()
    
    assert data["applicant_id"] == "APP_API_TEST"
    assert 300 <= data["creditbridge_score"] <= 900
    assert 0.0 <= data["repayment_probability"] <= 1.0
    assert data["risk_category"] in {"Low Risk", "Medium Risk", "High Risk"}
    assert "explanation" in data
    assert "top_positive_factors" in data["explanation"]

def test_get_applicant_explanation():
    response = client.get("/api/applicants/APP_00001/explanation")
    assert response.status_code == 200
    data = response.json()
    assert "top_positive_factors" in data
    assert "causality_disclaimer" in data

def test_get_fairness_report():
    response = client.get("/api/fairness")
    assert response.status_code == 200
    data = response.json()
    assert "attribute_audits" in data or "overall_performance" in data

def test_get_model_metrics():
    response = client.get("/api/model/metrics")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, dict)

def test_get_model_info():
    response = client.get("/api/model/info")
    assert response.status_code == 200
    data = response.json()
    assert data["model_name"] == "CreditBridge Champion Scoring Model"
    assert "features" in data
