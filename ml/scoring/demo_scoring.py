import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

import json
import pandas as pd
from ml.scoring.scoring import CreditBridgeScoringEngine

def run_scoring_demonstration():
    print("===============================================================")
    print("             CREDITBRIDGE SCORING ENGINE DEMONSTRATION         ")
    print("===============================================================\n")
    
    engine = CreditBridgeScoringEngine(model_dir="ml/models")
    
    # 1. Load sample synthetic applicants from dataset
    df = pd.read_csv("data/synthetic_applicants.csv")
    
    # Select applicants across high, medium, and high-risk profiles
    high_risk_idx = df[df['target_repayment'] == 0].index[0]
    medium_idx = df[df['target_repayment'] == 1].index[15]
    high_score_idx = df[df['target_repayment'] == 1].index[0]
    
    sample_indices = [high_score_idx, medium_idx, high_risk_idx]
    samples = df.iloc[sample_indices].to_dict(orient="records")
    
    results = []
    for i, applicant_data in enumerate(samples):
        res = engine.score_applicant(applicant_data)
        results.append(res)
        
        print(f"--- Applicant #{i+1}: {res['applicant_id']} ---")
        print(f"  Monthly Income         : ${applicant_data['monthly_income']:,.2f}")
        print(f"  Utility Punctuality    : {applicant_data['utility_on_time_count']} / {applicant_data['utility_bill_count']} bills")
        print(f"  Repayment History      : {applicant_data['repayment_history']}")
        print(f"  Repayment Probability  : {res['repayment_probability']:.4f} ({res['repayment_probability']*100:.2f}%)")
        print(f"  CreditBridge Score     : {res['creditbridge_score']} / 900")
        print(f"  Risk Category          : {res['risk_category']}")
        print(f"  Decision Recommendation: {res['recommendation']}")
        print(f"  Disclaimer             : {res['disclaimer'][:75]}...\n")

if __name__ == "__main__":
    run_scoring_demonstration()
