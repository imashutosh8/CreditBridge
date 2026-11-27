import datetime
import re
from typing import Dict, Any, Optional

class FieldValidator:
    def parse_date_to_iso(self, date_str: Optional[str]) -> Optional[str]:
        """Normalizes date string to YYYY-MM-DD ISO format."""
        if not date_str:
            return None

        clean_str = date_str.strip()
        
        # Try YYYY-MM-DD or YYYY/MM/DD
        match1 = re.match(r'^([0-9]{4})[-/]([0-9]{1,2})[-/]([0-9]{1,2})$', clean_str)
        if match1:
            try:
                y, m, d = int(match1.group(1)), int(match1.group(2)), int(match1.group(3))
                dt = datetime.date(y, m, d)
                return dt.isoformat()
            except ValueError:
                return None

        # Try DD-MM-YYYY or DD/MM/YYYY
        match2 = re.match(r'^([0-9]{1,2})[-/]([0-9]{1,2})[-/]([0-9]{4})$', clean_str)
        if match2:
            try:
                d, m, y = int(match2.group(1)), int(match2.group(2)), int(match2.group(3))
                dt = datetime.date(y, m, d)
                return dt.isoformat()
            except ValueError:
                return None

        return None

    def mask_account_number(self, account_no: Optional[str]) -> Optional[str]:
        """Masks account numbers for applicant privacy (e.g. XXXX-XXXX-4912)."""
        if not account_no:
            return None
            
        clean = re.sub(r'[^A-Za-z0-9]', '', account_no)
        if len(clean) <= 4:
            return "XXXX-" + clean
            
        visible = clean[-4:]
        return f"XXXX-XXXX-{visible}"

    def validate_and_format(
        self,
        raw_fields: Dict[str, Any],
        provider_type: str,
        provider_confidence: float
    ) -> Dict[str, Any]:
        """
        Validates amounts, normalizes dates, masks sensitive account numbers,
        and evaluates confidence score C in [0.0, 1.0].
        """
        # 1. Amount Due
        amount_due: Optional[float] = None
        if "amount_due_raw" in raw_fields:
            try:
                val = float(raw_fields["amount_due_raw"])
                if val >= 0:
                    amount_due = round(val, 2)
            except ValueError:
                amount_due = None

        # 2. Payment Amount
        payment_amount: Optional[float] = None
        if "payment_amount_raw" in raw_fields:
            try:
                val = float(raw_fields["payment_amount_raw"])
                if val >= 0:
                    payment_amount = round(val, 2)
            except ValueError:
                payment_amount = None

        # Fallback payment amount to amount_due if status is PAID
        payment_status = raw_fields.get("payment_status", "UNKNOWN")
        if payment_status == "PAID" and payment_amount is None and amount_due is not None:
            payment_amount = amount_due

        # 3. Dates
        bill_date = self.parse_date_to_iso(raw_fields.get("bill_date_raw"))
        due_date = self.parse_date_to_iso(raw_fields.get("due_date_raw"))
        billing_period = raw_fields.get("billing_period")

        # 4. Mask Account Number
        account_number_masked = self.mask_account_number(raw_fields.get("account_number_raw"))

        # 5. Evaluate Confidence Score
        confidence_points = provider_confidence * 0.40
        if amount_due is not None: confidence_points += 0.20
        if bill_date is not None or due_date is not None: confidence_points += 0.20
        if payment_status != "UNKNOWN": confidence_points += 0.20
        
        confidence = round(min(0.98, max(0.20, confidence_points)), 2)

        return {
            "provider_type": provider_type,
            "bill_date": bill_date,
            "billing_period": billing_period,
            "due_date": due_date,
            "amount_due": amount_due,
            "payment_amount": payment_amount,
            "payment_status": payment_status,
            "account_number_masked": account_number_masked,
            "confidence": confidence
        }

field_validator = FieldValidator()
