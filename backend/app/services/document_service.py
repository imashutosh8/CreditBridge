import os
import uuid
import datetime
from typing import Tuple, Optional, Dict, Any
from fastapi import UploadFile
from sqlalchemy.orm import Session

from backend.app.core.config import settings
from backend.app.db.models import UploadedDocument

class DocumentService:
    def validate_pdf_content(self, file_content: bytes, filename: str) -> Tuple[bool, str]:
        """
        Performs strict PDF validation:
        1. Checks extension (.pdf)
        2. Checks file size against MAX_FILE_SIZE_MB
        3. Inspects header bytes for '%PDF-' signature (prevents renamed executables)
        """
        # 1. Extension check
        ext = os.path.splitext(filename)[1].lower()
        if ext != ".pdf":
            return False, f"Invalid file format '{ext}'. Only .pdf files are accepted."

        # 2. File size check
        max_bytes = settings.MAX_FILE_SIZE_MB * 1024 * 1024
        if len(file_content) > max_bytes:
            return False, f"File size exceeds the maximum limit of {settings.MAX_FILE_SIZE_MB} MB."

        if len(file_content) == 0:
            return False, "Unable to read this document. File is empty."

        # 3. Header bytes %PDF- check
        if not file_content.startswith(b"%PDF-"):
            return False, "Invalid PDF header signature. File is corrupted or not a genuine PDF."

        return True, "Validated successfully."

    def save_metadata(self, db: Session, upload_id: str, doc_data: Dict[str, Any]) -> UploadedDocument:
        """Saves document metadata record to database."""
        doc = UploadedDocument(
            upload_id=upload_id,
            document_id=doc_data["document_id"],
            file_name=doc_data["file_name"],
            file_size_bytes=doc_data["file_size_bytes"],
            mime_type="application/pdf",
            upload_status=doc_data["upload_status"],
            processing_status=doc_data["processing_status"],
            error_message=doc_data.get("error_message")
        )
        try:
            db.add(doc)
            db.commit()
            db.refresh(doc)
        except Exception as err:
            db.rollback()
            print(f"DB Metadata Warning: {str(err)}")
        return doc

document_service = DocumentService()
