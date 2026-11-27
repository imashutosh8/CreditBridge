import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

import argparse
import joblib
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from xgboost import XGBClassifier

from ml.features.feature_engineering import CreditFeaturePipeline
from ml.evaluation.evaluate import compute_classification_metrics, save_evaluation_report, generate_comparison_dataframe

def train_and_evaluate_models(data_path: str, output_dir: str, seed: int = 42):
    """
    Main training workflow:
    1. Loads dataset
    2. Performs stratified Train/Val/Test split
    3. Fits Feature Pipeline without data leakage
    4. Trains Logistic Regression, Random Forest, and XGBoost models
    5. Evaluates metrics and exports models & reports
    """
    os.makedirs(output_dir, exist_ok=True)
    
    # 1. Load Dataset
    print(f"Loading dataset from: {data_path}")
    df = pd.read_csv(data_path)
    
    X_raw = df.drop(columns=['target_repayment'])
    y = df['target_repayment'].values
    
    # 2. Stratified Train / Validation / Test Split (70% Train, 15% Val, 15% Test)
    X_train_raw, X_temp_raw, y_train, y_temp = train_test_split(
        X_raw, y, test_size=0.30, random_state=seed, stratify=y
    )
    X_val_raw, X_test_raw, y_val, y_test = train_test_split(
        X_temp_raw, y_temp, test_size=0.50, random_state=seed, stratify=y_temp
    )
    
    print(f"Dataset Splits: Train={len(X_train_raw):,}, Val={len(X_val_raw):,}, Test={len(X_test_raw):,}")
    
    # 3. Fit Feature Pipeline ONLY on Training Data (Prevent Leakage)
    feature_pipeline = CreditFeaturePipeline()
    feature_pipeline.fit(X_train_raw)
    
    X_train_pred, X_train_sens = feature_pipeline.transform(X_train_raw)
    X_val_pred, X_val_sens = feature_pipeline.transform(X_val_raw)
    X_test_pred, X_test_sens = feature_pipeline.transform(X_test_raw)
    
    # 4. Standard Scaler for Linear Models (Fitted on Train only)
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train_pred)
    X_val_scaled = scaler.transform(X_val_pred)
    X_test_scaled = scaler.transform(X_test_pred)
    
    # Save Pipeline & Scaler
    joblib.dump(feature_pipeline, os.path.join(output_dir, "feature_pipeline.joblib"))
    joblib.dump(scaler, os.path.join(output_dir, "scaler.joblib"))
    
    # Save test sets for downstream evaluation / auditing
    X_test_pred.to_csv(os.path.join(output_dir, "X_test_predictive.csv"), index=False)
    X_test_sens.to_csv(os.path.join(output_dir, "X_test_sensitive.csv"), index=False)
    pd.Series(y_test, name="target_repayment").to_csv(os.path.join(output_dir, "y_test.csv"), index=False)
    
    # 5. Model Definitions
    models = {
        "Logistic Regression": {
            "model": LogisticRegression(C=1.0, solver='lbfgs', max_iter=1000, random_state=seed),
            "scaled": True,
            "filename": "logistic_regression.joblib"
        },
        "Random Forest": {
            "model": RandomForestClassifier(n_estimators=150, max_depth=8, min_samples_split=5, random_state=seed, n_jobs=-1),
            "scaled": False,
            "filename": "random_forest.joblib"
        },
        "XGBoost": {
            "model": XGBClassifier(n_estimators=150, max_depth=5, learning_rate=0.05, subsample=0.8, colsample_bytree=0.8, eval_metric='logloss', random_state=seed, n_jobs=-1),
            "scaled": False,
            "filename": "xgboost.joblib"
        }
    }
    
    test_results = {}
    best_auc = 0.0
    best_model_name = None
    best_model_obj = None
    
    # 6. Train and Evaluate Each Model
    for model_name, info in models.items():
        print(f"\nTraining {model_name}...")
        clf = info["model"]
        
        X_tr = X_train_scaled if info["scaled"] else X_train_pred
        X_te = X_test_scaled if info["scaled"] else X_test_pred
        
        clf.fit(X_tr, y_train)
        
        # Predict on Test Set
        y_pred = clf.predict(X_te)
        y_prob = clf.predict_proba(X_te)[:, 1]
        
        metrics = compute_classification_metrics(y_test, y_pred, y_prob)
        test_results[model_name] = metrics
        
        print(f"  {model_name} Test Results -> Accuracy: {metrics['accuracy']:.4f}, ROC-AUC: {metrics['roc_auc']:.4f}, F1: {metrics['f1_score']:.4f}")
        
        # Save individual model artifact
        model_filepath = os.path.join(output_dir, info["filename"])
        joblib.dump(clf, model_filepath)
        
        # Track Best Model based on ROC-AUC
        if metrics["roc_auc"] > best_auc:
            best_auc = metrics["roc_auc"]
            best_model_name = model_name
            best_model_obj = clf
            
    # Save Best Model as best_model.joblib
    print(f"\nSelect Best Model: {best_model_name} (ROC-AUC: {best_auc:.4f})")
    joblib.dump(best_model_obj, os.path.join(output_dir, "best_model.joblib"))
    
    # 7. Export Reports
    json_path = os.path.join(output_dir, "model_metrics.json")
    md_path = os.path.join(output_dir, "model_comparison.md")
    save_evaluation_report(test_results, json_path, md_path)
    
    print(f"\nModel evaluation summary saved to: {md_path}")
    print("\n" + generate_comparison_dataframe(test_results).to_string())

def main():
    parser = argparse.ArgumentParser(description="Train and evaluate CreditBridge models.")
    parser.add_argument("--data-path", type=str, default="data/synthetic_applicants.csv", help="Path to synthetic dataset")
    parser.add_argument("--output-dir", type=str, default="ml/models", help="Directory to save models and metrics")
    parser.add_argument("--seed", type=int, default=42, help="Random seed for reproducibility")
    
    args = parser.parse_args()
    train_and_evaluate_models(data_path=args.data_path, output_dir=args.output_dir, seed=args.seed)

if __name__ == "__main__":
    main()
