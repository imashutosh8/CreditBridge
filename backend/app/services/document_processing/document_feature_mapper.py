from typing import List, Dict, Any, Tuple, Optional

class DocumentFeatureMapper:
    """
    Maps extracted document financial fields into the feature schema expected
    by the CreditBridge ML feature engineering pipeline and champion model.
    """
    def map_documents_to_features(self, documents: List[Dict[str, Any]]) -> Tuple[bool, Optional[Dict[str, Any]], Optional[List[str]], Optional[str]]:
        """
        Processes extracted document metadata.
        Returns:
            (is_sufficient, feature_dict, missing_signals, message)
        """
        # Filter valid documents with non-null extracted_data
        valid_docs = [
            doc.get("extracted_data") for doc in documents
            if doc and doc.get("upload_status") == "success" and doc.get("extracted_data") is not None
        ]

        if len(valid_docs) == 0:
            return False, None, ["utility_bill_count", "recharge_consistency"], "We need more financial information to calculate a reliable prototype score."

        # Aggregate financial signals
        utility_bills = [d for d in valid_docs if d.get("provider_type") in ["Electricity", "Water"]]
        mobile_bills = [d for d in valid_docs if d.get("provider_type") == "Mobile"]
        
        utility_bill_count = len(utility_bills)
        utility_on_time_count = sum(1 for d in utility_bills if d.get("payment_status") == "PAID")
        
        mobile_recharge_count = len(mobile_bills)
        recharge_consistency = 0.85 if mobile_recharge_count > 0 else 0.50

        all_amounts = [d.get("amount_due") or d.get("payment_amount") for d in valid_docs if (d.get("amount_due") or d.get("payment_amount")) is not None]
        monthly_transaction_count = len(valid_docs)
        monthly_transaction_volume = sum(all_amounts) if len(all_amounts) > 0 else 1500.0

        paid_count = sum(1 for d in valid_docs if d.get("payment_status") == "PAID")
        repayment_history = round(paid_count / max(1, len(valid_docs)), 2)

        # Build feature dictionary compatible with pipeline
        estimated_income = max(30000.0, monthly_transaction_volume * 10)
        
        feature_dict = {
            "applicant_id": "APP_DOC_DERIVED",
            "age": 35,
            "gender": "Female",
            "region": "Urban",
            "income_bracket": "Medium",
            "monthly_income": estimated_income,
            "utility_bill_count": float(utility_bill_count),
            "utility_on_time_count": float(utility_on_time_count),
            "mobile_recharge_count": int(mobile_recharge_count),
            "recharge_consistency": float(recharge_consistency),
            "monthly_transaction_count": int(monthly_transaction_count),
            "monthly_transaction_volume": float(monthly_transaction_volume),
            "transaction_volatility": 0.15,
            "business_months": 24,
            "inventory_purchase_frequency": 4,
            "income_growth": 0.05,
            "repayment_history": float(repayment_history)
        }

        return True, feature_dict, None, None

document_feature_mapper = DocumentFeatureMapper()
