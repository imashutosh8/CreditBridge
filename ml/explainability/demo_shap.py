import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

import pandas as pd
from ml.explainability.shap_explainer import CreditSHAPExplainer

def run_shap_demonstration():
    print("=========================================================================")
    print("             CREDITBRIDGE SHAP EXPLAINABILITY DEMONSTRATION              ")
    print("=========================================================================\n")
    
    explainer = CreditSHAPExplainer(model_dir="ml/models")
    
    # 1. Load dataset and select 5 diverse applicant profiles
    df = pd.read_csv("data/synthetic_applicants.csv")
    
    # Pick 5 diverse applicants across low, medium, and high credit scores
    sample_indices = [0, 2, 15, 42, 105]
    samples = df.iloc[sample_indices].to_dict(orient="records")
    
    for idx, applicant in enumerate(samples):
        res = explainer.get_prediction_explanation(applicant, top_k=3)
        
        print(f"=========================================================================")
        print(f" APPLICANT #{idx+1}: {res['applicant_id']}")
        print(f"-------------------------------------------------------------------------")
        print(f" CreditBridge Score     : {res['creditbridge_score']} / 900")
        print(f" Repayment Probability  : {res['repayment_probability']:.4f} ({res['repayment_probability']*100:.2f}%)")
        print(f" Risk Category & Decision: {res['risk_category']} -> [{res['recommendation']}]")
        print(f"\n TOP POSITIVE FACTORS (Boosting Score):")
        if res['top_positive_factors']:
            for factor in res['top_positive_factors']:
                print(f"   [+] {factor}")
        else:
            print("   (No significant positive factors identified)")
            
        print(f"\n TOP NEGATIVE FACTORS (Reducing Score):")
        if res['top_negative_factors']:
            for factor in res['top_negative_factors']:
                print(f"   [-] {factor}")
        else:
            print("   (No significant negative factors identified)")
            
        print(f"\n CAUSALITY DISCLAIMER:")
        print(f"   {res['causality_disclaimer']}")
        print("=========================================================================\n")

if __name__ == "__main__":
    run_shap_demonstration()
