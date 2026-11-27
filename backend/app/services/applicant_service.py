import os
import pandas as pd
from typing import Dict, Any, Optional, List

DATA_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../data/synthetic_applicants.csv"))

class ApplicantService:
    def __init__(self, data_path: str = DATA_PATH):
        self.data_path = data_path
        self._df_cache: Optional[pd.DataFrame] = None

    def _get_data(self) -> pd.DataFrame:
        if self._df_cache is None:
            if os.path.exists(self.data_path):
                self._df_cache = pd.read_csv(self.data_path)
            else:
                self._df_cache = pd.DataFrame()
        return self._df_cache

    def get_applicants(self, page: int = 1, limit: int = 20) -> Dict[str, Any]:
        df = self._get_data()
        total = len(df)
        start_idx = (page - 1) * limit
        end_idx = start_idx + limit
        
        sliced_df = df.iloc[start_idx:end_idx].copy()
        # Clean NaNs to None for JSON compatibility
        records = sliced_df.where(pd.notnull(sliced_df), None).to_dict(orient="records")
        
        return {
            "total": total,
            "page": page,
            "limit": limit,
            "applicants": records
        }

    def get_applicant_by_id(self, applicant_id: str) -> Optional[Dict[str, Any]]:
        df = self._get_data()
        if df.empty:
            return None
            
        matches = df[df['applicant_id'] == applicant_id]
        if matches.empty:
            return None
            
        record = matches.iloc[0].where(pd.notnull(matches.iloc[0]), None).to_dict()
        return record

applicant_service = ApplicantService()
