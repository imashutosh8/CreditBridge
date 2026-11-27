import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import io
import pytest
from reportlab.pdfgen import canvas
from fastapi.testclient import TestClient
from backend.app.main import app

client = TestClient(app)

def create_sample_bill_pdf_bytes(provider="Electricity") -> bytes:
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer)
    c.drawString(100, 750, f"STATE {provider.upper()} BOARD")
    c.drawString(100, 725, f"{provider} Utility Bill Invoice # 984123")
    c.drawString(100, 700, "Account No: 9841238491")
    c.drawString(100, 675, "Bill Date: 2026-05-15")
    c.drawString(100, 650, "Due Date: 2026-05-30")
    c.drawString(100, 625, "Amount Due: $1,250.00")
    c.drawString(100, 600, "Status: PAID")
    c.save()
    return buffer.getvalue()

def test_end_to_end_applicant_flow_pdf_to_report():
    # 1. Create PDF
    pdf_bytes = create_sample_bill_pdf_bytes("Electricity")
    files = [("files", ("electricity_bill.pdf", io.BytesIO(pdf_bytes), "application/pdf"))]
    
    # 2. Upload PDF
    upload_res = client.post("/api/documents/upload", files=files)
    assert upload_res.status_code == 200
    upload_data = upload_res.json()
    assert upload_data["status"] == "success"
    assert upload_data["documents"][0]["extracted_data"]["provider_type"] == "Electricity"
    
    # 3. Calculate Score
    score_res = client.post("/api/documents/score", json={
        "upload_id": upload_data["upload_id"],
        "documents": upload_data["documents"]
    })
    assert score_res.status_code == 200
    score_data = score_res.json()
    assert score_data["status"] == "success"
    assert 300 <= score_data["creditbridge_score"] <= 900
    assert score_data["risk_category"] in ["Low Risk", "Medium Risk", "High Risk"]

    # 4. Generate & Download PDF Credit Report
    report_res = client.post("/api/documents/report/pdf", json={
        "lang": "en",
        "applicant_id": "APP_E2E_1001",
        "creditbridge_score": score_data["creditbridge_score"],
        "repayment_probability": score_data["repayment_probability"],
        "risk_category": score_data["risk_category"]
    })
    assert report_res.status_code == 200
    assert report_res.headers["content-type"] == "application/pdf"
    assert report_res.content.startswith(b"%PDF-")

def test_bilingual_hindi_flow():
    pdf_bytes = create_sample_bill_pdf_bytes("Water")
    files = [("files", ("water_bill.pdf", io.BytesIO(pdf_bytes), "application/pdf"))]
    
    upload_res = client.post("/api/documents/upload", files=files)
    upload_data = upload_res.json()
    
    score_res = client.post("/api/documents/score", json={
        "upload_id": upload_data["upload_id"],
        "documents": upload_data["documents"]
    })
    score_data = score_res.json()
    
    report_res = client.post("/api/documents/report/pdf", json={
        "lang": "hi",
        "applicant_id": "APP_E2E_HI_1002",
        "creditbridge_score": score_data["creditbridge_score"],
        "repayment_probability": score_data["repayment_probability"],
        "risk_category": score_data["risk_category"]
    })
    assert report_res.status_code == 200
    assert report_res.content.startswith(b"%PDF-")

def test_edge_cases_and_error_handling():
    # Empty Upload
    empty_res = client.post("/api/documents/upload", files=[])
    assert empty_res.status_code in [400, 422]

    # Invalid File Extension
    script_bytes = b"echo 'malicious script'"
    invalid_files = [("files", ("script.sh", io.BytesIO(script_bytes), "text/plain"))]
    invalid_res = client.post("/api/documents/upload", files=invalid_files)
    assert invalid_res.status_code == 200
    assert invalid_res.json()["documents"][0]["upload_status"] == "failed"

    # Scanned PDF Fallback
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer)
    c.save()
    scanned_pdf = buffer.getvalue()
    scanned_files = [("files", ("scanned_image.pdf", io.BytesIO(scanned_pdf), "application/pdf"))]
    scanned_res = client.post("/api/documents/upload", files=scanned_files)
    assert scanned_res.status_code == 200
    assert scanned_res.json()["documents"][0]["processing_status"] == "rejected"
    assert "We couldn't read this document" in scanned_res.json()["documents"][0]["error_message"]

    # Insufficient Information
    score_res = client.post("/api/documents/score", json={"documents": []})
    assert score_res.status_code == 200
    assert score_res.json()["status"] == "insufficient_information"

def test_security_status_and_route_isolation():
    res = client.get("/api/security/status")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "active"
    assert "/dashboard" in data["protected_routes"]
    assert "/model" in data["protected_routes"]
