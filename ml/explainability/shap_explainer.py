import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

import joblib
import shap
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from typing import Dict, List, Any, Union, Optional, Tuple

from ml.scoring.scoring import CreditBridgeScoringEngine

CAUSALITY_DISCLAIMER = (
    "SHAP feature contributions represent statistical model attributions toward the prediction score. "
    "They reflect mathematical associations within the synthetic dataset, NOT direct physical causality. "
    "Modifying a single behavioral metric does not guarantee an immediate change in real-world credit risk."
)

FEATURE_DESCRIPTIONS = {
    'payment_punctuality_ratio': ('Strong on-time utility payment record', 'Irregular or late utility bill payments'),
    'repayment_history_imputed': ('Solid past credit repayment history', 'Lower past micro-credit repayment score'),
    'transaction_consistency_score': ('Consistent digital transaction history', 'Inconsistent digital wallet activity'),
    'recharge_consistency_score': ('Regular mobile airtime top-up habit', 'Infrequent or inconsistent airtime recharges'),
    'business_stability_score': ('Established business tenure & inventory activity', 'Short business tenure or low inventory activity'),
    'transaction_growth_rate': ('Positive 6-month income growth', 'Declining or negative income trajectory'),
    'income_volatility_index': ('Stable cash flow relative to earnings', 'High income volatility relative to earnings'),
    'average_transaction_value': ('High average digital transfer amount', 'Low average digital transfer size'),
    'utility_payment_streak': ('Long streak of on-time utility payments', 'Short utility bill payment streak'),
    'financial_activity_score': ('Strong overall digital financial activity', 'Limited overall digital wallet activity'),
    'log_monthly_income': ('Higher estimated monthly income', 'Lower estimated monthly income'),
    'log_transaction_volume': ('Strong monthly digital transaction volume', 'Low monthly digital transaction volume'),
    'transaction_volatility': ('Stable transaction volume over time', 'High monthly transaction volume fluctuation'),
    'mobile_recharge_count': ('Frequent monthly mobile airtime top-ups', 'Low monthly mobile airtime top-ups'),
    'recharge_consistency': ('High airtime recharge regularity', 'Low airtime recharge regularity'),
    'monthly_transaction_count': ('High monthly transaction frequency', 'Low monthly transaction frequency'),
    'business_months': ('Longer micro-business operation tenure', 'Short micro-business operation tenure'),
    'inventory_purchase_frequency': ('Regular inventory restocking frequency', 'Low inventory restocking frequency'),
    'repayment_history_missing': ('Established credit history', 'First-time credit applicant without prior history')
}

class CreditSHAPExplainer:
    """
    SHAP Explainability Engine for CreditBridge.
    Computes local feature attributions and translates them into user-friendly explanations.
    """
    def __init__(self, scoring_engine: Optional[CreditBridgeScoringEngine] = None, model_dir: str = "ml/models"):
        self.scoring_engine = scoring_engine or CreditBridgeScoringEngine(model_dir=model_dir)
        self.model = self.scoring_engine.model
        self.pipeline = self.scoring_engine.pipeline
        self.scaler = self.scoring_engine.scaler
        self.explainer = None
        self._init_explainer()

    def _init_explainer(self):
        """Initializes appropriate SHAP explainer based on model type."""
        if self.model is None:
            raise RuntimeError("Model is not loaded in scoring engine.")
            
        # Load test set background data for baseline explainer if available
        bg_path = os.path.join(self.scoring_engine.model_dir, "X_test_predictive.csv")
        if os.path.exists(bg_path):
            bg_df = pd.read_csv(bg_path).head(100)
            if self.scaler is not None and hasattr(self.model, 'coef_'):
                bg_data = self.scaler.transform(bg_df)
            else:
                bg_data = bg_df
        else:
            # Dummy background
            bg_data = np.zeros((10, self.model.n_features_in_)) if hasattr(self.model, 'n_features_in_') else np.zeros((10, 19))

        if hasattr(self.model, 'coef_'):
            # LinearExplainer for Logistic Regression
            self.explainer = shap.LinearExplainer(self.model, bg_data)
        elif hasattr(self.model, 'get_booster') or hasattr(self.model, 'feature_importances_'):
            # TreeExplainer for XGBoost / Random Forest
            self.explainer = shap.TreeExplainer(self.model)
        else:
            self.explainer = shap.Explainer(self.model, bg_data)

    def _transform_applicant(self, applicant_data: Union[Dict[str, Any], pd.DataFrame]) -> Tuple[pd.DataFrame, np.ndarray, Dict[str, Any]]:
        """Transforms applicant raw payload into feature vector and scoring result."""
        score_res = self.scoring_engine.score_applicant(applicant_data)
        
        if isinstance(applicant_data, dict):
            df_input = pd.DataFrame([applicant_data])
        else:
            df_input = applicant_data.copy()

        X_pred, _ = self.pipeline.transform(df_input)
        
        if self.scaler is not None and hasattr(self.model, 'coef_'):
            X_input = self.scaler.transform(X_pred)
        else:
            X_input = X_pred.values if isinstance(X_pred, pd.DataFrame) else X_pred
            
        return X_pred, X_input, score_res

    def compute_shap_values(self, X_input: np.ndarray) -> np.ndarray:
        """Computes raw SHAP values for feature matrix X_input."""
        shap_vals = self.explainer.shap_values(X_input)
        if isinstance(shap_vals, list):
            # Binary classification list format -> pick class 1 (repayment)
            return shap_vals[1]
        elif len(shap_vals.shape) == 3:
            return shap_vals[:, :, 1]
        return shap_vals

    def get_top_features(self, applicant_data: Union[Dict[str, Any], pd.DataFrame], top_k: int = 5) -> List[Dict[str, Any]]:
        """Returns top K features sorted by absolute SHAP attribution magnitude."""
        X_pred, X_input, _ = self._transform_applicant(applicant_data)
        shap_vals = self.compute_shap_values(X_input)[0]
        feature_names = list(X_pred.columns)

        feature_shap_pairs = []
        for name, val in zip(feature_names, shap_vals):
            feature_shap_pairs.append({
                "feature_name": name,
                "shap_value": round(float(val), 4),
                "abs_impact": abs(float(val))
            })

        feature_shap_pairs.sort(key=lambda x: x["abs_impact"], reverse=True)
        return feature_shap_pairs[:top_k]

    def get_prediction_explanation(self, applicant_data: Union[Dict[str, Any], pd.DataFrame], top_k: int = 3) -> Dict[str, Any]:
        """
        Generates full SHAP prediction explanation with non-technical, human-readable
        positive and negative factors, score contributions, and causality disclaimer.
        """
        X_pred, X_input, score_res = self._transform_applicant(applicant_data)
        shap_vals = self.compute_shap_values(X_input)[0]
        feature_names = list(X_pred.columns)

        # Scale SHAP logit attributions into approximate score points (~600 points total range)
        # Scaling factor: derivative d(Score)/d(logit) = 600 * p * (1 - p)
        prob = score_res["repayment_probability"]
        scaling_factor = 600.0 * prob * (1.0 - prob)
        score_points = (shap_vals * scaling_factor).round()

        positive_factors = []
        negative_factors = []
        feature_contributions = {}

        # Sort features by SHAP value
        sorted_indices = np.argsort(shap_vals)[::-1]

        for idx in sorted_indices:
            feat_name = feature_names[idx]
            s_val = shap_vals[idx]
            pts = int(score_points[idx])
            feature_contributions[feat_name] = round(float(s_val), 4)

            pos_desc, neg_desc = FEATURE_DESCRIPTIONS.get(
                feat_name,
                (f"Favorable {feat_name.replace('_', ' ')}", f"Unfavorable {feat_name.replace('_', ' ')}")
            )

            if s_val > 0.01:
                pts_str = f" (+{pts} pts)" if pts != 0 else ""
                positive_factors.append(f"{pos_desc}{pts_str}")
            elif s_val < -0.01:
                pts_str = f" ({pts} pts)" if pts != 0 else ""
                negative_factors.append(f"{neg_desc}{pts_str}")

        return {
            "applicant_id": score_res["applicant_id"],
            "creditbridge_score": score_res["creditbridge_score"],
            "repayment_probability": score_res["repayment_probability"],
            "risk_category": score_res["risk_category"],
            "recommendation": score_res["recommendation"],
            "top_positive_factors": positive_factors[:top_k],
            "top_negative_factors": negative_factors[:top_k],
            "feature_contributions": feature_contributions,
            "causality_disclaimer": CAUSALITY_DISCLAIMER
        }

    def plot_feature_importance(self, applicant_data: Union[Dict[str, Any], pd.DataFrame], output_path: str = "shap_explanation.png"):
        """Generates a visual SHAP feature attribution bar chart for an applicant."""
        X_pred, X_input, score_res = self._transform_applicant(applicant_data)
        shap_vals = self.compute_shap_values(X_input)[0]
        feature_names = list(X_pred.columns)

        # Sort by magnitude
        sorted_idx = np.argsort(np.abs(shap_vals))[-10:]  # top 10
        sorted_names = [feature_names[i] for i in sorted_idx]
        sorted_vals = [shap_vals[i] for i in sorted_idx]
        colors = ['#10b981' if v > 0 else '#ef4444' for v in sorted_vals]

        plt.figure(figsize=(9, 5))
        plt.barh(sorted_names, sorted_vals, color=colors)
        plt.xlabel("SHAP Value (Impact on Repayment Probability)")
        plt.title(f"SHAP Feature Attribution: {score_res['applicant_id']} (Score: {score_res['creditbridge_score']})")
        plt.axvline(0, color='black', linewidth=0.8, linestyle='--')
        plt.tight_layout()
        plt.savefig(output_path, dpi=150)
        plt.close()
        return output_path
