from pydantic import BaseModel, Field
from typing import Optional

class ExtractedFinancialDataSchema(BaseModel):
    provider_type: str = Field(..., description="Document type: Electricity, Water, Mobile, Internet, Other/Unknown")
    bill_date: Optional[str] = Field(None, description="ISO Bill Date (YYYY-MM-DD)")
    billing_period: Optional[str] = Field(None, description="Service billing period range")
    due_date: Optional[str] = Field(None, description="ISO Due Date (YYYY-MM-DD)")
    amount_due: Optional[float] = Field(None, description="Total amount due in currency units")
    payment_amount: Optional[float] = Field(None, description="Amount paid in currency units")
    payment_status: str = Field("UNKNOWN", description="Payment status: PAID, UNPAID, OVERDUE, UNKNOWN")
    account_number_masked: Optional[str] = Field(None, description="Masked account number (e.g. XXXX-XXXX-1234)")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Extraction confidence score in [0.0, 1.0]")
