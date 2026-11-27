import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "..")))

from backend.app.services.document_processing.report_generator import credit_report_generator

def verify_pdf_generation():
    sample_data = {
        "applicant_id": "APP_REF_984123",
        "creditbridge_score": 792,
        "repayment_probability": 0.892,
        "risk_category": "Low Risk"
    }

    # 1. Generate English PDF
    pdf_en = credit_report_generator.generate_pdf(sample_data, lang="en")
    path_en = os.path.abspath("creditbridge_report_en.pdf")
    with open(path_en, "wb") as f:
        f.write(pdf_en)
    print(f"Generated English PDF Report: {path_en} ({len(pdf_en)} bytes)")

    # 2. Generate Hindi PDF
    pdf_hi = credit_report_generator.generate_pdf(sample_data, lang="hi")
    path_hi = os.path.abspath("creditbridge_report_hi.pdf")
    with open(path_hi, "wb") as f:
        f.write(pdf_hi)
    print(f"Generated Hindi PDF Report: {path_hi} ({len(pdf_hi)} bytes)")

if __name__ == "__main__":
    verify_pdf_generation()
