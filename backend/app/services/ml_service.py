import os
import json
import joblib
import pandas as pd
from typing import Dict, Any, Optional

from ml.scoring.scoring import CreditBridgeScoringEngine
from ml.explainability.shap_explainer import CreditSHAPExplainer
from ml.fairness.fairness_audit import CreditFairnessAuditor

MODEL_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../ml/models"))

class MLService:
    """
    Singleton ML Service managing scoring engine, SHAP explainer,
    and fairness auditor instances.
    """
    def __init__(self, model_dir: str = MODEL_DIR):
        self.model_dir = model_dir
        self.scoring_engine: Optional[CreditBridgeScoringEngine] = None
        self.shap_explainer: Optional[CreditSHAPExplainer] = None
        self.fairness_auditor: Optional[CreditFairnessAuditor] = None
        self.is_initialized = False

    def initialize(self):
        """Initializes model components on startup."""
        if not self.is_initialized:
            print(f"Initializing ML Services from: {self.model_dir}")
            self.scoring_engine = CreditBridgeScoringEngine(model_dir=self.model_dir)
            self.shap_explainer = CreditSHAPExplainer(scoring_engine=self.scoring_engine)
            self.fairness_auditor = CreditFairnessAuditor()
            self.is_initialized = True

    def score_and_explain(self, applicant_data: Dict[str, Any]) -> Dict[str, Any]:
        self.initialize()
        # 1. Compute Score
        score_res = self.scoring_engine.score_applicant(applicant_data)
        # 2. Compute SHAP Explanation
        explanation = self.shap_explainer.get_prediction_explanation(applicant_data, top_k=3)
        
        return {
            "applicant_id": score_res["applicant_id"],
            "repayment_probability": score_res["repayment_probability"],
            "creditbridge_score": score_res["creditbridge_score"],
            "risk_category": score_res["risk_category"],
            "recommendation": score_res["recommendation"],
            "explanation": {
                "top_positive_factors": explanation["top_positive_factors"],
                "top_negative_factors": explanation["top_negative_factors"],
                "feature_contributions": explanation["feature_contributions"],
                "causality_disclaimer": explanation["causality_disclaimer"]
            },
            "disclaimer": score_res["disclaimer"]
        }

    def get_explanation_by_applicant(self, applicant_data: Dict[str, Any]) -> Dict[str, Any]:
        self.initialize()
        return self.shap_explainer.get_prediction_explanation(applicant_data, top_k=5)

    def get_fairness_report(self) -> Dict[str, Any]:
        self.initialize()
        json_path = os.path.join(self.model_dir, "fairness_audit.json")
        if os.path.exists(json_path):
            with open(json_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        
        # Fallback to computing on test set if report missing
        X_test_pred_path = os.path.join(self.model_dir, "X_test_predictive.csv")
        X_test_sens_path = os.path.join(self.model_dir, "X_test_sensitive.csv")
        y_test_path = os.path.join(self.model_dir, "y_test.csv")
        
        if os.path.exists(X_test_pred_path):
            X_test_pred = pd.read_csv(X_test_pred_path)
            X_test_sens = pd.read_csv(X_test_sens_path)
            y_test = pd.read_csv(y_test_path)['target_repayment'].values
            
            scaler_path = os.path.join(self.model_dir, "scaler.joblib")
            if os.path.exists(scaler_path) and hasattr(self.scoring_engine.model, 'coef_'):
                scaler = joblib.load(scaler_path)
                X_test_input = scaler.transform(X_test_pred)
            else:
                X_test_input = X_test_pred
                
            y_pred = self.scoring_engine.model.predict(X_test_input)
            return self.fairness_auditor.run_full_audit(y_test, y_pred, X_test_sens)
            
        return {"error": "Fairness report not found."}

    def get_model_metrics(self) -> Dict[str, Any]:
        json_path = os.path.join(self.model_dir, "model_metrics.json")
        if os.path.exists(json_path):
            with open(json_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {"error": "Model metrics report not found."}

    def get_model_info(self) -> Dict[str, Any]:
        self.initialize()
        model_obj = self.scoring_engine.model
        algorithm_name = type(model_obj).__name__ if model_obj else "Unknown"
        
        feature_names = []
        if self.scoring_engine.pipeline and hasattr(self.scoring_engine.pipeline, 'fitted_medians'):
            feature_names = [
                'log_monthly_income', 'log_transaction_volume', 'repayment_history_imputed',
                'repayment_history_missing', 'transaction_volatility', 'mobile_recharge_count',
                'recharge_consistency', 'monthly_transaction_count', 'business_months',
                'inventory_purchase_frequency', 'payment_punctuality_ratio', 'income_volatility_index',
                'transaction_consistency_score', 'recharge_consistency_score', 'business_stability_score',
                'transaction_growth_rate', 'average_transaction_value', 'utility_payment_streak',
                'financial_activity_score'
            ]
            
        return {
            "model_name": "CreditBridge Champion Scoring Model",
            "model_version": "0.1.0",
            "algorithm": algorithm_name,
            "feature_count": len(feature_names),
            "features": feature_names,
            "protected_attributes_excluded": ["gender", "age", "region", "income_bracket"]
        }

ml_service = MLService()
