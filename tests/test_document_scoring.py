import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import pytest
from fastapi.testclient import TestClient
from backend.app.main import app
from backend.app.services.document_processing.document_scoring_service import document_scoring_service

client = TestClient(app)

def test_document_scoring_success_pipeline():
    sample_docs = [
        {
            "upload_status": "success",
            "file_name": "electricity_bill.pdf",
            "extracted_data": {
                "provider_type": "Electricity",
                "bill_date": "2026-05-15",
                "due_date": "2026-05-30",
                "amount_due": 1250.0,
                "payment_amount": 1250.0,
                "payment_status": "PAID",
                "account_number_masked": "XXXX-XXXX-8491",
                "confidence": 0.98
            }
        },
        {
            "upload_status": "success",
            "file_name": "water_bill.pdf",
            "extracted_data": {
                "provider_type": "Water",
                "bill_date": "2026-05-10",
                "due_date": "2026-05-25",
                "amount_due": 485.50,
                "payment_amount": 485.50,
                "payment_status": "PAID",
                "account_number_masked": "XXXX-XXXX-9482",
                "confidence": 0.98
            }
        }
    ]

    res = document_scoring_service.score_documents(sample_docs)
    assert res["status"] == "success"
    assert 300 <= res["creditbridge_score"] <= 900
    assert 0.0 <= res["repayment_probability"] <= 1.0
    assert res["risk_category"] in ["Low Risk", "Medium Risk", "High Risk"]
    assert "academic" in res["disclaimer"].lower()

def test_document_scoring_insufficient_information():
    res = document_scoring_service.score_documents([])
    assert res["status"] == "insufficient_information"
    assert "We need more financial information" in res["message"]
    assert res["creditbridge_score"] is None
    assert res["repayment_probability"] is None
    assert res["risk_category"] is None

def test_api_score_from_documents_endpoint():
    payload = {
        "documents": [
            {
                "upload_status": "success",
                "file_name": "electricity_bill.pdf",
                "extracted_data": {
                    "provider_type": "Electricity",
                    "amount_due": 1250.0,
                    "payment_status": "PAID"
                }
            }
        ]
    }

    response = client.post("/api/documents/score", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    assert 300 <= data["creditbridge_score"] <= 900
