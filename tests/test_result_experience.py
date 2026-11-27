import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import pytest
from backend.app.services.document_processing.document_scoring_service import document_scoring_service

def test_document_scoring_disclaimer():
    sample_docs = [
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
    res = document_scoring_service.score_documents(sample_docs)
    assert res["status"] == "success"
    assert "academic" in res["disclaimer"].lower()
    assert "cibil" in res["disclaimer"].lower() or "synthetic" in res["disclaimer"].lower()

def test_insufficient_information_payload():
    res = document_scoring_service.score_documents([])
    assert res["status"] == "insufficient_information"
    assert res["creditbridge_score"] is None
    assert "We need more financial information to calculate a reliable prototype score." in res["message"]
