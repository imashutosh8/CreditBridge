import datetime
from sqlalchemy.orm import Session
from backend.app.core.config import settings
from backend.app.db.models import UploadedDocument

class DocumentRetentionService:
    def purge_expired_documents(self, db: Session, retention_hours: int = None) -> int:
        """
        Deletes document metadata records older than DOCUMENT_RETENTION_HOURS.
        Returns: count of deleted records.
        """
        hours = retention_hours or settings.DOCUMENT_RETENTION_HOURS
        cutoff = datetime.datetime.utcnow() - datetime.timedelta(hours=hours)

        try:
            query = db.query(UploadedDocument).filter(UploadedDocument.created_at < cutoff)
            count = query.count()
            query.delete(synchronize_session=False)
            db.commit()
            return count
        except Exception as err:
            db.rollback()
            print(f"Retention Cleanup Error: {str(err)}")
            return 0

document_retention_service = DocumentRetentionService()
