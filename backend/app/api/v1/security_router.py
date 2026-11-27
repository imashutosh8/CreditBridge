from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from backend.app.core.config import settings
from backend.app.db.session import get_db
from backend.app.services.document_retention_service import document_retention_service

router = APIRouter(prefix="/security", tags=["Security Governance"])

@router.get("/status", summary="Get System Security & Privacy Governance Status")
async def get_security_status():
    """Returns system security status, non-execution policy, and privacy controls."""
    return {
        "status": "active",
        "retention_policy_hours": settings.DOCUMENT_RETENTION_HOURS,
        "max_file_size_mb": settings.MAX_FILE_SIZE_MB,
        "max_documents_per_request": settings.MAX_DOCUMENTS_PER_REQUEST,
        "non_execution_policy": "Strict in-memory PDF parsing only. Files are never saved to disk or executed.",
        "privacy_policy": "Sensitive identifiers (account numbers, customer IDs) are masked (e.g. XXXX-XXXX-1234). Raw SHAP logits and model weights are excluded from public API responses.",
        "protected_routes": ["/dashboard", "/applicants", "/model", "/fairness"]
    }

@router.post("/cleanup", summary="Trigger Manual Retention Cleanup of Expired Documents")
async def trigger_document_cleanup(
    retention_hours: int = settings.DOCUMENT_RETENTION_HOURS,
    db: Session = Depends(get_db)
):
    """Purges expired document metadata records older than retention_hours."""
    purged_count = document_retention_service.purge_expired_documents(db, retention_hours=retention_hours)
    return {
        "status": "success",
        "message": f"Purged {purged_count} document metadata records older than {retention_hours} hours.",
        "purged_count": purged_count
    }
