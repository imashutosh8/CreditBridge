import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import io
import datetime
import pytest
from fastapi.testclient import TestClient
from backend.app.main import app
from backend.app.core.config import settings
from backend.app.services.document_retention_service import document_retention_service
from backend.app.services.document_processing.field_validator import field_validator

client = TestClient(app)

def test_security_status_endpoint():
    response = client.get("/api/security/status")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "active"
    assert data["retention_policy_hours"] == 24
    assert data["max_file_size_mb"] == 10
    assert "in-memory" in data["non_execution_policy"].lower()
    assert "/dashboard" in data["protected_routes"]

def test_sensitive_account_masking():
    masked = field_validator.mask_account_number("9841238491")
    assert masked == "XXXX-XXXX-8491"
    assert "984123" not in masked

def test_non_executable_pdf_rejection():
    file_bytes = b"#!/bin/bash\necho 'malicious script'"
    files = [("files", ("malicious_script.sh", io.BytesIO(file_bytes), "text/plain"))]
    
    response = client.post("/api/documents/upload", files=files)
    assert response.status_code == 200
    data = response.json()
    assert data["documents"][0]["upload_status"] == "failed"
    assert "Only .pdf files are accepted" in data["documents"][0]["error_message"]

def test_security_settings_configuration():
    assert settings.MAX_FILE_SIZE_MB == 10
    assert settings.MAX_DOCUMENTS_PER_REQUEST == 5
    assert settings.DOCUMENT_RETENTION_HOURS == 24
