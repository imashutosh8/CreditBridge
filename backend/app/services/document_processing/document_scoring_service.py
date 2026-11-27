from typing import List, Dict, Any
from backend.app.services.ml_service import ml_service
from backend.app.services.document_processing.document_feature_mapper import document_feature_mapper

class DocumentScoringService:
    def score_documents(self, documents: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Runs complete document inference pipeline:
        Document data -> feature mapping -> preprocessor -> trained model -> CreditBridge score.
        """
        is_sufficient, feature_dict, missing_signals, msg = document_feature_mapper.map_documents_to_features(documents)
        
        if not is_sufficient or feature_dict is None:
            return {
                "status": "insufficient_information",
                "message": msg or "We need more financial information to calculate a reliable prototype score.",
                "missing_signals": missing_signals or ["utility_bill_count", "recharge_consistency"],
                "creditbridge_score": None,
                "repayment_probability": None,
                "risk_category": None,
                "recommendation": None,
                "explanation": None,
                "disclaimer": "CreditBridge is an academic prototype using synthetic data. This score is not a real lending decision."
            }

        # Run inference on trained champion model
        score_res = ml_service.score_and_explain(feature_dict)
        
        return {
            "status": "success",
            "message": "Score calculated from uploaded PDF bills using trained champion model.",
            "creditbridge_score": score_res["creditbridge_score"],
            "repayment_probability": score_res["repayment_probability"],
            "risk_category": score_res["risk_category"],
            "recommendation": score_res["recommendation"],
            "explanation": score_res["explanation"],
            "disclaimer": score_res["disclaimer"]
        }

document_scoring_service = DocumentScoringService()
