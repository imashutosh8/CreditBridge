import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "..")))

import io
import json
from pypdf import PdfWriter
from reportlab.pdfgen import canvas
from backend.app.services.document_processing.pdf_extractor import pdf_extractor
from backend.app.services.document_processing.document_classifier import document_classifier
from backend.app.services.document_processing.field_extractor import field_extractor
from backend.app.services.document_processing.field_validator import field_validator

def create_synthetic_pdf_bytes(lines: list) -> bytes:
    """Generates a synthetic PDF in memory with selectable text."""
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer)
    y = 750
    for line in lines:
        c.drawString(100, y, line)
        y -= 25
    c.save()
    return buffer.getvalue()

def run_extraction_demo():
    print("=" * 70)
    print(" CREDITBRIDGE - PHASE 4 FINANCIAL EXTRACTION DEMONSTRATION")
    print("=" * 70)

    # 1. Electricity Bill PDF
    elec_pdf = create_synthetic_pdf_bytes([
        "STATE ELECTRICITY UTILITY BOARD",
        "Electricity Bill Invoice # 9841238",
        "Account No: 9841238491",
        "Bill Date: 2026-05-15",
        "Due Date: 2026-05-30",
        "Billing Period: 2026-04-01 to 2026-04-30",
        "Meter Reading: 420 kWh",
        "Amount Due: $1,250.00",
        "Status: PAID IN FULL"
    ])

    # 2. Water Bill PDF
    water_pdf = create_synthetic_pdf_bytes([
        "MUNICIPAL WATER & SEWERAGE BOARD",
        "Municipal Water Supply Statement",
        "Account Number: 8492019482",
        "Bill Date: 2026-05-10",
        "Due Date: 2026-05-25",
        "Billing Period: 2026-04-01 to 2026-04-30",
        "Usage: 4,500 Liters",
        "Total Due: $485.50",
        "Status: PAID"
    ])

    # 3. Mobile Telecom PDF
    mobile_pdf = create_synthetic_pdf_bytes([
        "AIRTIME TELECOM SERVICES LTD",
        "Mobile Postpaid Cellular Invoice",
        "Customer ID: 7729104812",
        "Invoice Date: 2026-05-01",
        "Payment Due: 2026-05-15",
        "Total Amount Payable: $299.00",
        "Payment Status: UNPAID"
    ])

    # 4. Scanned PDF (Minimal/No selectable text)
    buffer_scanned = io.BytesIO()
    c_scanned = canvas.Canvas(buffer_scanned)
    c_scanned.save()
    scanned_pdf = buffer_scanned.getvalue()

    sample_documents = [
        ("electricity_bill.pdf", elec_pdf),
        ("water_bill.pdf", water_pdf),
        ("mobile_invoice.pdf", mobile_pdf),
        ("scanned_image_bill.pdf", scanned_pdf)
    ]

    for filename, pdf_bytes in sample_documents:
        print(f"\n[Document] {filename}")
        text, is_scanned, scan_error = pdf_extractor.extract_text(pdf_bytes)
        
        if is_scanned:
            output = {
                "file_name": filename,
                "processing_status": "rejected",
                "error_message": scan_error,
                "extracted_data": None
            }
        else:
            provider_type, provider_confidence = document_classifier.classify_document(text)
            raw_fields = field_extractor.extract_fields(text)
            val_fields = field_validator.validate_and_format(raw_fields, provider_type, provider_confidence)
            output = {
                "file_name": filename,
                "processing_status": "validated",
                "extracted_data": val_fields
            }
            
        print(json.dumps(output, indent=2))

if __name__ == "__main__":
    run_extraction_demo()
