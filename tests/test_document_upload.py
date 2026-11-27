import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import io
import pytest
from fastapi.testclient import TestClient
from backend.app.main import app

client = TestClient(app)

from reportlab.pdfgen import canvas

def create_dummy_pdf_bytes(valid=True) -> bytes:
    """Creates dummy bytes for PDF testing."""
    if valid:
        buffer = io.BytesIO()
        c = canvas.Canvas(buffer)
        c.drawString(100, 750, "Electricity Utility Bill Invoice Amount Due $1250.00 Date 2026-05-15")
        c.save()
        return buffer.getvalue()
    else:
        return b"THIS_IS_NOT_A_PDF_FILE_HEADER_TEXT_EXECUTABLE"

def test_valid_pdf_upload():
    pdf_bytes = create_dummy_pdf_bytes(valid=True)
    files = [("files", ("electricity_bill.pdf", io.BytesIO(pdf_bytes), "application/pdf"))]
    
    response = client.post("/api/documents/upload", files=files)
    assert response.status_code == 200
    data = response.json()
    
    assert data["status"] == "success"
    assert data["total_files"] == 1
    assert data["documents"][0]["upload_status"] == "success"
    assert data["documents"][0]["processing_status"] == "validated"
    assert data["documents"][0]["file_name"] == "electricity_bill.pdf"

def test_invalid_file_extension_rejection():
    file_bytes = b"echo 'malicious script'"
    files = [("files", ("script.sh", io.BytesIO(file_bytes), "text/plain"))]
    
    response = client.post("/api/documents/upload", files=files)
    assert response.status_code == 200
    data = response.json()
    
    assert data["status"] == "failed"
    assert data["documents"][0]["upload_status"] == "failed"
    assert data["documents"][0]["processing_status"] == "rejected"
    assert "Only .pdf files are accepted" in data["documents"][0]["error_message"]

def test_corrupted_pdf_header_signature_rejection():
    fake_pdf_bytes = create_dummy_pdf_bytes(valid=False)
    files = [("files", ("corrupted_bill.pdf", io.BytesIO(fake_pdf_bytes), "application/pdf"))]
    
    response = client.post("/api/documents/upload", files=files)
    assert response.status_code == 200
    data = response.json()
    
    assert data["status"] == "failed"
    assert data["documents"][0]["upload_status"] == "failed"
    assert "Invalid PDF header signature" in data["documents"][0]["error_message"]

def test_multiple_valid_pdfs_upload():
    pdf1 = create_dummy_pdf_bytes(valid=True)
    pdf2 = create_dummy_pdf_bytes(valid=True)
    
    files = [
        ("files", ("electricity.pdf", io.BytesIO(pdf1), "application/pdf")),
        ("files", ("water_bill.pdf", io.BytesIO(pdf2), "application/pdf"))
    ]
    
    response = client.post("/api/documents/upload", files=files)
    assert response.status_code == 200
    data = response.json()
    
    assert data["status"] == "success"
    assert data["total_files"] == 2
    assert len(data["documents"]) == 2

def test_file_count_limit_exceeded():
    pdf = create_dummy_pdf_bytes(valid=True)
    files = [("files", (f"bill_{i}.pdf", io.BytesIO(pdf), "application/pdf")) for i in range(6)]
    
    response = client.post("/api/documents/upload", files=files)
    assert response.status_code == 400
    data = response.json()
    assert "Exceeded maximum documents" in data["detail"]
