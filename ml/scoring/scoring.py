import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

import joblib
import numpy as np
import pandas as pd
from typing import Dict, Any, Union, Optional, Tuple
from dataclasses import dataclass

ACADEMIC_DISCLAIMER = (
    "CreditBridge Score is an academic research prototype scoring scale (300–900) "
    "derived from synthetic alternative financial data. It is NOT an official CIBIL, FICO, "
    "or credit bureau rating."
)

@dataclass
class ScoringConfig:
    min_score: int = 300
    max_score: int = 900
    low_risk_threshold: int = 750
    medium_risk_threshold: int = 600

    def get_risk_category_and_recommendation(self, score: int) -> Tuple[str, str]:
        """Maps score to risk category and decision recommendation based on thresholds."""
        if score >= self.low_risk_threshold:
            return "Low Risk", "Auto-Approve"
        elif score >= self.medium_risk_threshold:
            return "Medium Risk", "Manual Review"
        else:
            return "High Risk", "Decline"

class CreditBridgeScoringEngine:
    """
    Core CreditBridge scoring engine.
    Converts ML repayment probabilities into a 300–900 CreditBridge score scale.
    """
    def __init__(self, model_dir: str = "ml/models", config: Optional[ScoringConfig] = None):
        self.model_dir = model_dir
        self.config = config or ScoringConfig()
        self.pipeline = None
        self.scaler = None
        self.model = None
        self._load_artifacts()

    def _load_artifacts(self):
        """Loads feature engineering pipeline, scaler, and best ML model from disk."""
        pipeline_path = os.path.join(self.model_dir, "feature_pipeline.joblib")
        model_path = os.path.join(self.model_dir, "best_model.joblib")
        scaler_path = os.path.join(self.model_dir, "scaler.joblib")

        if os.path.exists(pipeline_path):
            self.pipeline = joblib.load(pipeline_path)
        if os.path.exists(model_path):
            self.model = joblib.load(model_path)
        if os.path.exists(scaler_path):
            self.scaler = joblib.load(scaler_path)

    def probability_to_score(self, probability: float) -> int:
        """
        Converts repayment probability [0.0, 1.0] into a 300–900 CreditBridge score integer.
        Raises ValueError for probabilities outside [0.0, 1.0].
        """
        if not (0.0 <= probability <= 1.0):
            raise ValueError(f"Probability must be between 0.0 and 1.0, got: {probability}")
        
        score_range = self.config.max_score - self.config.min_score
        raw_score = self.config.min_score + (probability * score_range)
        clamped_score = int(np.clip(round(raw_score), self.config.min_score, self.config.max_score))
        return clamped_score

    def score_applicant(self, applicant_data: Union[Dict[str, Any], pd.DataFrame]) -> Dict[str, Any]:
        """
        Processes an applicant's alternative financial features and returns
        repayment probability, CreditBridge score, risk category, recommendation, and disclaimer.
        """
        if self.model is None or self.pipeline is None:
            raise RuntimeError("Model artifacts not loaded. Ensure trained models exist in model_dir.")

        if isinstance(applicant_data, dict):
            df_input = pd.DataFrame([applicant_data])
        else:
            df_input = applicant_data.copy()

        applicant_id = str(df_input['applicant_id'].iloc[0]) if 'applicant_id' in df_input.columns else "APP_UNKNOWN"

        # Transform using feature pipeline
        X_pred, _ = self.pipeline.transform(df_input)

        # Apply scaling if scaler exists and model uses linear coefficients
        if self.scaler is not None and hasattr(self.model, 'coef_'):
            X_input = self.scaler.transform(X_pred)
        else:
            X_input = X_pred

        # Predict probability
        prob = float(self.model.predict_proba(X_input)[0, 1])
        score = self.probability_to_score(prob)
        risk_cat, rec = self.config.get_risk_category_and_recommendation(score)

        return {
            "applicant_id": applicant_id,
            "repayment_probability": round(prob, 4),
            "creditbridge_score": score,
            "risk_category": risk_cat,
            "recommendation": rec,
            "disclaimer": ACADEMIC_DISCLAIMER
        }
