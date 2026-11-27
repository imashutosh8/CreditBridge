# CreditBridge — Security & Data Privacy Governance

This document outlines the security architecture, data privacy controls, file handling policies, and access controls implemented in **CreditBridge** (Phase 8 Security Hardening).

---

## 1. File Security & Non-Execution Policy

CreditBridge enforces strict, multi-layered file validation for all applicant utility and telecom bill uploads:

1. **MIME Type Validation**: Requests are validated for `application/pdf` MIME type.
2. **Extension Check**: Only `.pdf` file extensions are permitted.
3. **File Size Limit**: Enforced via `MAX_FILE_SIZE_MB = 10` (configurable via environment variables).
4. **Request Batch Limit**: Enforced via `MAX_DOCUMENTS_PER_REQUEST = 5` files per upload request.
5. **Header Signature Verification**: Reads the initial file bytes to verify the `%PDF-` binary signature, rejecting renamed executables, scripts, or corrupted files.
6. **Non-Execution Policy**: Uploaded PDF streams are processed strictly **in-memory** using `pypdf`. Files are never written to disk as executable binaries, nor are shell execution commands invoked on uploaded content.

---

## 2. Data Privacy & Sensitive Field Masking

To protect applicant privacy:

1. **No Raw Content Logging**: Raw PDF bill text, account numbers, and personal identifiers are never written to application logs, console outputs, or persistent storage.
2. **Masked Financial Identifiers**: All account numbers, customer IDs, and consumer numbers extracted from PDF bills are masked (e.g. `XXXX-XXXX-8491`) before being returned in API payloads or saved to the database.
3. **ML Technical Isolation**: Raw SHAP logit vectors, feature weights, and internal model parameter matrices are strictly excluded from public applicant API endpoints and translated into plain language statements instead.

---

## 3. Temporary Document Retention Policy

CreditBridge implements automated document metadata retention governance:

- **Configurable Retention Period**: Governed by `DOCUMENT_RETENTION_HOURS = 24` in `backend/app/core/config.py`.
- **Automated Retention Service**: [`DocumentRetentionService`](file:///d:/Projects/CreditScore/backend/app/services/document_retention_service.py) purges metadata records older than the retention threshold.
- **Admin Cleanup Endpoint**: Accessible via `POST /api/security/cleanup`.

---

## 4. Database & Storage Security

- **Minimal Metadata Logging**: The `uploaded_documents` MySQL database table stores only necessary operational metadata (`upload_id`, `document_id`, `file_name`, `file_size_bytes`, `upload_status`, `processing_status`, `error_message`, `created_at`).
- **Zero Binary Storage**: Raw binary PDF contents are **never** stored permanently in the database.

---

## 5. API Security & Access Control

1. **CORS Restrictions**: Configured via `CORS_ORIGINS` in `Settings` restricting origin domains.
2. **Input Validation**: All incoming requests are strictly validated using Pydantic v2 schemas.
3. **Applicant & Lender Isolation**: Public applicants have zero access to ML governance models, fairness metrics, or internal applicant directories.
4. **Internal Route Protection**: Lender routes (`/dashboard`, `/applicants`, `/model`, `/fairness`) are protected by `LenderRouteGuard` requiring passkey authorization.
5. **Production Error Masking**: Unhandled exceptions return generic HTTP status messages without exposing internal stack traces.

---

## 6. Academic Prototype Disclaimer

All public interfaces and generated PDF reports prominently feature the mandatory academic disclaimer:

> *"CreditBridge Score is an academic research prototype generated from uploaded financial documents. It is not an official CIBIL/FICO score and does not guarantee loan approval."*
