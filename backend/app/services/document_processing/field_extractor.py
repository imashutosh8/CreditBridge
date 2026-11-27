import re
from typing import Dict, Any, Optional

class FieldExtractor:
    def extract_fields(self, text: str) -> Dict[str, Any]:
        """
        Parses document text using regex patterns to extract financial fields.
        """
        if not text:
            return {}

        extracted = {}

        # 1. Amount Due Pattern (e.g. "Amount Due: $125.50" or "Total Due: 1250.00")
        amount_match = re.search(
            r'(?:amount\s*due|total\s*due|net\s*payable|amount\s*payable|total\s*amount)[\s:]*[\$₹€£]?\s*([0-9]+(?:,[0-9]{3})*(?:\.[0-9]{2})?)',
            text, re.IGNORECASE
        )
        if amount_match:
            extracted["amount_due_raw"] = amount_match.group(1).replace(",", "")

        # 2. Payment Amount Pattern (e.g. "Paid: $125.50" or "Payment Amount: 1250.00")
        paid_match = re.search(
            r'(?:payment\s*amount|amount\s*paid|paid\s*amount|total\s*paid)[\s:]*[\$₹€£]?\s*([0-9]+(?:,[0-9]{3})*(?:\.[0-9]{2})?)',
            text, re.IGNORECASE
        )
        if paid_match:
            extracted["payment_amount_raw"] = paid_match.group(1).replace(",", "")

        # 3. Bill Date Pattern (e.g. "Bill Date: 2026-05-15" or "Date: 15/05/2026")
        bill_date_match = re.search(
            r'(?:bill\s*date|invoice\s*date|issue\s*date|statement\s*date)[\s:]*([0-9]{4}[-/][0-9]{1,2}[-/][0-9]{1,2}|[0-9]{1,2}[-/][0-9]{1,2}[-/][0-9]{4})',
            text, re.IGNORECASE
        )
        if bill_date_match:
            extracted["bill_date_raw"] = bill_date_match.group(1)

        # 4. Due Date Pattern (e.g. "Due Date: 2026-05-30" or "Pay By: 30/05/2026")
        due_date_match = re.search(
            r'(?:due\s*date|pay\s*by|payment\s*due|due\s*on)[\s:]*([0-9]{4}[-/][0-9]{1,2}[-/][0-9]{1,2}|[0-9]{1,2}[-/][0-9]{1,2}[-/][0-9]{4})',
            text, re.IGNORECASE
        )
        if due_date_match:
            extracted["due_date_raw"] = due_date_match.group(1)

        # 5. Billing Period Pattern (e.g. "Billing Period: 2026-04-01 to 2026-04-30")
        period_match = re.search(
            r'(?:billing\s*period|service\s*period|period)[\s:]*([0-9]{4}[-/][0-9]{1,2}[-/][0-9]{1,2}\s*(?:to|-)\s*[0-9]{4}[-/][0-9]{1,2}[-/][0-9]{1,2}|[0-9]{1,2}[-/][0-9]{1,2}[-/][0-9]{4}\s*(?:to|-)\s*[0-9]{1,2}[-/][0-9]{1,2}[-/][0-9]{4})',
            text, re.IGNORECASE
        )
        if period_match:
            extracted["billing_period"] = period_match.group(1)

        # 6. Payment Status Pattern ("PAID", "UNPAID", "OVERDUE")
        t_upper = text.upper()
        if "STATUS: PAID" in t_upper or "PAYMENT RECEIVED" in t_upper or "PAID IN FULL" in t_upper or "STATUS: SUCCESSFUL" in t_upper:
            extracted["payment_status"] = "PAID"
        elif "STATUS: OVERDUE" in t_upper or "OVERDUE" in t_upper or "LATE PAYMENT" in t_upper:
            extracted["payment_status"] = "OVERDUE"
        elif "STATUS: UNPAID" in t_upper or "PENDING PAYMENT" in t_upper or "UNPAID" in t_upper:
            extracted["payment_status"] = "UNPAID"
        else:
            extracted["payment_status"] = "PAID" if "PAID" in t_upper else "UNKNOWN"

        # 7. Account Number Pattern (e.g. "Account No: 9841238491" or "Customer ID: 123456789")
        account_match = re.search(
            r'(?:account\s*(?:no|number|id)|customer\s*(?:no|id)|consumer\s*(?:no|id))[\s:]*([A-Z0-9-]{6,20})',
            text, re.IGNORECASE
        )
        if account_match:
            extracted["account_number_raw"] = account_match.group(1)

        return extracted

field_extractor = FieldExtractor()
