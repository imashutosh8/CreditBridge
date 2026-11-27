from pydantic import BaseModel, Field
from typing import List, Optional
from backend.app.schemas.extraction_schema import ExtractedFinancialDataSchema

class DocumentItemSchema(BaseModel):
    document_id: str = Field(..., description="Unique generated document ID")
    file_name: str = Field(..., description="Original filename without path")
    file_size_bytes: int = Field(..., description="File size in bytes")
    file_size_mb: float = Field(..., description="File size in megabytes")
    upload_status: str = Field(..., description="Upload status: success, failed")
    processing_status: str = Field(..., description="Processing status: validated, rejected")
    error_message: Optional[str] = Field(None, description="Detailed validation error message if rejected")
    extracted_data: Optional[ExtractedFinancialDataSchema] = Field(None, description="Structured financial fields extracted from PDF")

class DocumentUploadResponseSchema(BaseModel):
    upload_id: str = Field(..., description="Batch upload session identifier")
    total_files: int = Field(..., description="Total files processed in request")
    status: str = Field(..., description="Overall status: success, partial_success, failed")
    documents: List[DocumentItemSchema] = Field(..., description="List of validated document metadata items")
