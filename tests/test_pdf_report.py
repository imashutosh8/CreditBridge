import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import pytest
from fastapi.testclient import TestClient
from backend.app.main import app
from backend.app.services.document_processing.report_generator import credit_report_generator

client = TestClient(app)

def test_generate_pdf_report_en():
    data = {
        "applicant_id": "APP_TEST_101",
        "creditbridge_score": 780,
        "repayment_probability": 0.88,
        "risk_category": "Low Risk"
    }
    pdf_bytes = credit_report_generator.generate_pdf(data, lang="en")
    assert pdf_bytes.startswith(b"%PDF-")
    assert len(pdf_bytes) > 1000

def test_generate_pdf_report_hi():
    data = {
        "applicant_id": "APP_TEST_102",
        "creditbridge_score": 640,
        "repayment_probability": 0.65,
        "risk_category": "Medium Risk"
    }
    pdf_bytes = credit_report_generator.generate_pdf(data, lang="hi")
    assert pdf_bytes.startswith(b"%PDF-")
    assert len(pdf_bytes) > 1000

def test_api_pdf_report_endpoint():
    payload = {
        "lang": "en",
        "applicant_id": "APP_API_505",
        "creditbridge_score": 810,
        "repayment_probability": 0.92,
        "risk_category": "Low Risk"
    }
    response = client.post("/api/documents/report/pdf", json=payload)
    assert response.status_code == 200
    assert response.headers["content-type"] == "application/pdf"
    assert response.content.startswith(b"%PDF-")

def test_no_sensitive_ml_data_leakage():
    data = {
        "applicant_id": "APP_SEC_999",
        "creditbridge_score": 750,
        "repayment_probability": 0.82,
        "risk_category": "Low Risk"
    }
    pdf_bytes = credit_report_generator.generate_pdf(data, lang="en")
    pdf_str = pdf_bytes.decode('latin-1')

    # Strict check: No sensitive ML model names, raw SHAP logits, or internal DB keywords
    forbidden_terms = ["xgboost", "logisticregression", "randomforest", "shap_logit", "mysql_pass", "secret_key"]
    for term in forbidden_terms:
        assert term not in pdf_str.lower()
