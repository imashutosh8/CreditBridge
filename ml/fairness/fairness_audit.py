import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from typing import Dict, List, Any, Union, Optional, Tuple

from fairlearn.metrics import (
    MetricFrame,
    selection_rate,
    true_positive_rate,
    false_positive_rate,
    demographic_parity_difference,
    equalized_odds_difference
)
from fairlearn.postprocessing import ThresholdOptimizer
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score

SENSITIVE_COLUMNS = ['gender', 'region', 'income_bracket']

def compute_group_fairness_metrics(y_true: np.ndarray, y_pred: np.ndarray, sensitive_series: pd.Series) -> Dict[str, Any]:
    """
    Computes selection rate, TPR, FPR, demographic parity difference,
    equal opportunity difference, and disparate impact ratio for a single sensitive attribute.
    """
    df_temp = pd.DataFrame({
        'y_true': y_true,
        'y_pred': y_pred,
        'sensitive': sensitive_series.values if isinstance(sensitive_series, pd.Series) else sensitive_series
    })
    
    group_names = df_temp['sensitive'].unique()
    group_metrics = {}
    
    for g in group_names:
        sub = df_temp[df_temp['sensitive'] == g]
        if len(sub) == 0:
            continue
            
        n_count = len(sub)
        s_rate = float(np.mean(sub['y_pred'] == 1))
        
        # TPR = Recall
        tp = np.sum((sub['y_pred'] == 1) & (sub['y_true'] == 1))
        fn = np.sum((sub['y_pred'] == 0) & (sub['y_true'] == 1))
        tpr = float(tp / (tp + fn)) if (tp + fn) > 0 else 0.0
        
        # FPR
        fp = np.sum((sub['y_pred'] == 1) & (sub['y_true'] == 0))
        tn = np.sum((sub['y_pred'] == 0) & (sub['y_true'] == 0))
        fpr = float(fp / (fp + tn)) if (fp + tn) > 0 else 0.0
        
        group_metrics[str(g)] = {
            "count": int(n_count),
            "selection_rate": round(s_rate, 4),
            "true_positive_rate": round(tpr, 4),
            "false_positive_rate": round(fpr, 4)
        }
        
    # Aggregate parity metrics
    selection_rates = [m["selection_rate"] for m in group_metrics.values()]
    tpr_rates = [m["true_positive_rate"] for m in group_metrics.values()]
    
    max_sr = max(selection_rates) if selection_rates else 0.0
    min_sr = min(selection_rates) if selection_rates else 0.0
    
    dp_diff = round(max_sr - min_sr, 4)
    eo_diff = round(max(tpr_rates) - min(tpr_rates), 4) if tpr_rates else 0.0
    di_ratio = round(min_sr / max_sr, 4) if max_sr > 0 else 1.0
    
    passes_80_rule = di_ratio >= 0.80
    
    return {
        "attribute": sensitive_series.name if hasattr(sensitive_series, 'name') else "sensitive_attribute",
        "groups": group_metrics,
        "demographic_parity_difference": dp_diff,
        "equal_opportunity_difference": eo_diff,
        "disparate_impact_ratio": di_ratio,
        "passes_80_rule": passes_80_rule
    }

class CreditFairnessAuditor:
    """
    Fairness and Responsible-AI auditor for CreditBridge models.
    """
    def __init__(self, sensitive_cols: Optional[List[str]] = None):
        self.sensitive_cols = sensitive_cols or SENSITIVE_COLUMNS

    def run_full_audit(self, y_true: np.ndarray, y_pred: np.ndarray, X_sensitive: pd.DataFrame) -> Dict[str, Any]:
        """
        Executes fairness audit across all specified protected demographic attributes.
        """
        audit_results = {}
        overall_acc = round(float(accuracy_score(y_true, y_pred)), 4)
        overall_f1 = round(float(f1_score(y_true, y_pred, zero_division=0)), 4)
        
        audit_results["overall_performance"] = {
            "accuracy": overall_acc,
            "f1_score": overall_f1,
            "overall_selection_rate": round(float(np.mean(y_pred == 1)), 4)
        }
        
        attribute_audits = {}
        for col in self.sensitive_cols:
            if col in X_sensitive.columns:
                attribute_audits[col] = compute_group_fairness_metrics(y_true, y_pred, X_sensitive[col])
                
        audit_results["attribute_audits"] = attribute_audits
        return audit_results

    def apply_threshold_optimizer(
        self,
        model: Any,
        X_train: pd.DataFrame,
        y_train: np.ndarray,
        X_test: pd.DataFrame,
        y_test: np.ndarray,
        sensitive_train: pd.Series,
        sensitive_test: pd.Series,
        constraint: str = "equalized_odds"
    ) -> Tuple[Any, np.ndarray, Dict[str, Any]]:
        """
        Experiments with Fairlearn ThresholdOptimizer post-processing mitigation
        to reduce demographic parity / equal opportunity differences.
        """
        optimizer = ThresholdOptimizer(
            estimator=model,
            constraints=constraint,
            predict_method='predict_proba',
            prefit=True
        )
        
        optimizer.fit(X_train, y_train, sensitive_features=sensitive_train)
        y_pred_mitigated = optimizer.predict(X_test, sensitive_features=sensitive_test)
        
        mitigated_fairness = compute_group_fairness_metrics(y_test, y_pred_mitigated, sensitive_test)
        return optimizer, y_pred_mitigated, mitigated_fairness

    def plot_fairness_comparison(self, audit_results: Dict[str, Any], output_path: str = "fairness_comparison.png"):
        """
        Generates group comparison bar charts for Selection Rates and True Positive Rates.
        """
        attr_audits = audit_results.get("attribute_audits", {})
        num_attrs = len(attr_audits)
        if num_attrs == 0:
            return None
            
        fig, axes = plt.subplots(num_attrs, 2, figsize=(14, 4 * num_attrs))
        if num_attrs == 1:
            axes = np.expand_dims(axes, axis=0)
            
        for i, (attr_name, metrics) in enumerate(attr_audits.items()):
            groups_dict = metrics["groups"]
            g_names = list(groups_dict.keys())
            s_rates = [groups_dict[g]["selection_rate"] for g in g_names]
            tpr_rates = [groups_dict[g]["true_positive_rate"] for g in g_names]
            
            # Selection Rate Plot
            axes[i, 0].bar(g_names, s_rates, color='#0284c7')
            axes[i, 0].set_ylabel("Selection / Approval Rate")
            axes[i, 0].set_title(f"{attr_name.title()}: Selection Rate (DP Diff = {metrics['demographic_parity_difference']})")
            axes[i, 0].set_ylim(0, 1.0)
            axes[i, 0].axhline(metrics["groups"][g_names[0]]["selection_rate"] * 0.8, color='red', linestyle='--', label='80% Disparate Impact Threshold')
            
            # TPR Plot
            axes[i, 1].bar(g_names, tpr_rates, color='#10b981')
            axes[i, 1].set_ylabel("True Positive Rate (Recall)")
            axes[i, 1].set_title(f"{attr_name.title()}: True Positive Rate (EO Diff = {metrics['equal_opportunity_difference']})")
            axes[i, 1].set_ylim(0, 1.0)
            
        plt.tight_layout()
        plt.savefig(output_path, dpi=150)
        plt.close()
        return output_path
