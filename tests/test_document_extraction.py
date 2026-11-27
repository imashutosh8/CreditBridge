import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import io
import pytest
from reportlab.pdfgen import canvas
from backend.app.services.document_processing.pdf_extractor import pdf_extractor
from backend.app.services.document_processing.document_classifier import document_classifier
from backend.app.services.document_processing.field_extractor import field_extractor
from backend.app.services.document_processing.field_validator import field_validator

def create_test_pdf_bytes(lines: list) -> bytes:
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer)
    y = 750
    for line in lines:
        c.drawString(100, y, line)
        y -= 25
    c.save()
    return buffer.getvalue()

def test_electricity_bill_extraction():
    pdf = create_test_pdf_bytes([
        "STATE ELECTRICITY UTILITY BOARD",
        "Electricity Bill Invoice",
        "Account No: 9841238491",
        "Bill Date: 2026-05-15",
        "Due Date: 2026-05-30",
        "Amount Due: $1,250.00",
        "Status: PAID"
    ])
    
    text, is_scanned, err = pdf_extractor.extract_text(pdf)
    assert not is_scanned
    assert "ELECTRICITY" in text.upper()
    
    cat, conf = document_classifier.classify_document(text)
    assert cat == "Electricity"
    
    raw = field_extractor.extract_fields(text)
    val = field_validator.validate_and_format(raw, cat, conf)
    
    assert val["provider_type"] == "Electricity"
    assert val["amount_due"] == 1250.0
    assert val["bill_date"] == "2026-05-15"
    assert val["due_date"] == "2026-05-30"
    assert val["payment_status"] == "PAID"
    assert val["account_number_masked"] == "XXXX-XXXX-8491"
    assert val["confidence"] >= 0.70

def test_water_bill_extraction():
    pdf = create_test_pdf_bytes([
        "MUNICIPAL WATER SUPPLY BOARD",
        "Water Bill Statement",
        "Account ID: 4829103841",
        "Total Due: $485.50",
        "Status: PAID"
    ])
    
    text, is_scanned, err = pdf_extractor.extract_text(pdf)
    assert not is_scanned
    cat, conf = document_classifier.classify_document(text)
    assert cat == "Water"
    
    raw = field_extractor.extract_fields(text)
    val = field_validator.validate_and_format(raw, cat, conf)
    
    assert val["provider_type"] == "Water"
    assert val["amount_due"] == 485.50

def test_mobile_bill_extraction():
    pdf = create_test_pdf_bytes([
        "AIRTIME TELECOM SERVICES",
        "Mobile Postpaid Bill Invoice",
        "Amount Payable: $299.00",
        "Status: UNPAID"
    ])
    
    text, is_scanned, err = pdf_extractor.extract_text(pdf)
    cat, conf = document_classifier.classify_document(text)
    assert cat == "Mobile"
    
    raw = field_extractor.extract_fields(text)
    val = field_validator.validate_and_format(raw, cat, conf)
    
    assert val["provider_type"] == "Mobile"
    assert val["amount_due"] == 299.00
    assert val["payment_status"] == "UNPAID"

def test_scanned_pdf_graceful_fallback():
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer)
    c.save()
    scanned_pdf = buffer.getvalue()
    
    text, is_scanned, err = pdf_extractor.extract_text(scanned_pdf)
    assert is_scanned
    assert "We couldn't read this document. Please upload a clearer PDF." in err

def test_account_number_masking_security():
    masked = field_validator.mask_account_number("9841238491")
    assert masked == "XXXX-XXXX-8491"
    assert "984123" not in masked

def test_invalid_dates_and_amounts_handling():
    iso_date = field_validator.parse_date_to_iso("invalid-date-string")
    assert iso_date is None
    
    raw_invalid = {"amount_due_raw": "abc_not_a_number"}
    val = field_validator.validate_and_format(raw_invalid, "Other/Unknown", 0.3)
    assert val["amount_due"] is None
