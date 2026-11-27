import json
import numpy as np
import pandas as pd
from typing import Dict, Any
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    confusion_matrix
)

def compute_classification_metrics(y_true: np.ndarray, y_pred: np.ndarray, y_prob: np.ndarray) -> Dict[str, Any]:
    """
    Computes standard binary classification evaluation metrics.
    """
    cm = confusion_matrix(y_true, y_pred)
    tn, fp, fn, tp = cm.ravel()
    
    return {
        "accuracy": round(float(accuracy_score(y_true, y_pred)), 4),
        "precision": round(float(precision_score(y_true, y_pred, zero_division=0)), 4),
        "recall": round(float(recall_score(y_true, y_pred, zero_division=0)), 4),
        "f1_score": round(float(f1_score(y_true, y_pred, zero_division=0)), 4),
        "roc_auc": round(float(roc_auc_score(y_true, y_prob)), 4),
        "confusion_matrix": {
            "tn": int(tn),
            "fp": int(fp),
            "fn": int(fn),
            "tp": int(tp)
        }
    }

def generate_comparison_dataframe(results_dict: Dict[str, Dict[str, Any]]) -> pd.DataFrame:
    """
    Converts model evaluation metrics dictionary into a formatted comparison DataFrame.
    """
    rows = []
    for model_name, metrics in results_dict.items():
        rows.append({
            "Model": model_name,
            "Accuracy": metrics["accuracy"],
            "Precision": metrics["precision"],
            "Recall": metrics["recall"],
            "F1-Score": metrics["f1_score"],
            "ROC-AUC": metrics["roc_auc"]
        })
    df = pd.DataFrame(rows)
    df.sort_values(by="ROC-AUC", ascending=False, inplace=True)
    df.reset_index(drop=True, inplace=True)
    return df

def save_evaluation_report(results_dict: Dict[str, Dict[str, Any]], json_path: str, md_path: str):
    """
    Saves metrics evaluation report as JSON and formatted Markdown.
    """
    # 1. Save JSON
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(results_dict, f, indent=2)
        
    # 2. Build Markdown Table
    df = generate_comparison_dataframe(results_dict)
    md_lines = []
    md_lines.append("# CreditBridge Model Evaluation & Comparison Report\n")
    md_lines.append("## Test Set Performance Summary\n")
    md_lines.append("| Model | Accuracy | Precision | Recall | F1-Score | ROC-AUC |")
    md_lines.append("| :--- | :--- | :--- | :--- | :--- | :--- |")
    for _, row in df.iterrows():
        md_lines.append(f"| **{row['Model']}** | {row['Accuracy']:.4f} | {row['Precision']:.4f} | {row['Recall']:.4f} | {row['F1-Score']:.4f} | **{row['ROC-AUC']:.4f}** |")
        
    md_lines.append("\n## Confusion Matrices\n")
    for model_name, metrics in results_dict.items():
        cm = metrics["confusion_matrix"]
        md_lines.append(f"### {model_name}")
        md_lines.append(f"- True Negatives (Defaulted correctly): `{cm['tn']}`")
        md_lines.append(f"- False Positives (Incorrectly Approved): `{cm['fp']}`")
        md_lines.append(f"- False Negatives (Incorrectly Denied): `{cm['fn']}`")
        md_lines.append(f"- True Positives (Repaid correctly): `{cm['tp']}`\n")
        
    with open(md_path, 'w', encoding='utf-8') as f:
        f.write("\n".join(md_lines))
