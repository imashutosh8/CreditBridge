import json
from typing import Dict, Any, Optional, List, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import desc

from backend.app.db.models import (
    Applicant, Application, Prediction, Score, Explanation, FairnessResult
)

class DBService:
    def create_or_get_applicant(self, db: Session, data: Dict[str, Any]) -> Applicant:
        applicant_id = data.get("applicant_id", "APP_UNKNOWN")
        applicant = db.query(Applicant).filter(Applicant.applicant_id == applicant_id).first()
        
        if not applicant:
            applicant = Applicant(
                applicant_id=applicant_id,
                age=data.get("age", 30),
                gender=data.get("gender", "Unknown"),
                region=data.get("region", "Unknown"),
                income_bracket=data.get("income_bracket", "Unknown"),
                monthly_income=data.get("monthly_income", 0.0)
            )
            db.add(applicant)
            db.commit()
            db.refresh(applicant)
        return applicant

    def create_application(self, db: Session, applicant_db_id: int, data: Dict[str, Any]) -> Application:
        application = Application(
            applicant_db_id=applicant_db_id,
            utility_bill_count=data.get("utility_bill_count"),
            utility_on_time_count=data.get("utility_on_time_count"),
            mobile_recharge_count=data.get("mobile_recharge_count", 0),
            recharge_consistency=data.get("recharge_consistency", 0.0),
            monthly_transaction_count=data.get("monthly_transaction_count", 0),
            monthly_transaction_volume=data.get("monthly_transaction_volume", 0.0),
            transaction_volatility=data.get("transaction_volatility", 0.0),
            business_months=data.get("business_months", 0),
            inventory_purchase_frequency=data.get("inventory_purchase_frequency", 0),
            income_growth=data.get("income_growth", 0.0),
            repayment_history=data.get("repayment_history"),
            status="evaluated"
        )
        db.add(application)
        db.commit()
        db.refresh(application)
        return application

    def save_prediction_score_explanation(
        self,
        db: Session,
        application_id: int,
        scoring_res: Dict[str, Any]
    ) -> Tuple[Prediction, Score, Explanation]:
        # 1. Prediction
        prediction = Prediction(
            application_id=application_id,
            repayment_probability=scoring_res["repayment_probability"],
            model_version="0.1.0"
        )
        # 2. Score
        score = Score(
            application_id=application_id,
            creditbridge_score=scoring_res["creditbridge_score"],
            risk_category=scoring_res["risk_category"],
            recommendation=scoring_res["recommendation"]
        )
        # 3. Explanation
        exp_data = scoring_res.get("explanation", {})
        explanation = Explanation(
            application_id=application_id,
            top_positive_factors=exp_data.get("top_positive_factors", []),
            top_negative_factors=exp_data.get("top_negative_factors", []),
            feature_contributions=exp_data.get("feature_contributions", {}),
            causality_disclaimer=exp_data.get("causality_disclaimer", "")
        )
        
        db.add(prediction)
        db.add(score)
        db.add(explanation)
        db.commit()
        db.refresh(prediction)
        db.refresh(score)
        db.refresh(explanation)
        
        return prediction, score, explanation

    def get_applicant_by_applicant_id(self, db: Session, applicant_id: str) -> Optional[Applicant]:
        return db.query(Applicant).filter(Applicant.applicant_id == applicant_id).first()

    def get_applicants_paginated(self, db: Session, page: int = 1, limit: int = 20) -> Tuple[List[Applicant], int]:
        total = db.query(Applicant).count()
        offset = (page - 1) * limit
        applicants = db.query(Applicant).offset(offset).limit(limit).all()
        return applicants, total

    def get_applicant_score_history(self, db: Session, applicant_id: str) -> List[Dict[str, Any]]:
        applicant = self.get_applicant_by_applicant_id(db, applicant_id)
        if not applicant:
            return []
            
        history = []
        applications = db.query(Application).filter(Application.applicant_db_id == applicant.id).order_by(desc(Application.created_at)).all()
        
        for app in applications:
            item = {
                "application_id": app.id,
                "application_date": app.created_at.isoformat(),
                "monthly_income": app.monthly_transaction_volume,
                "score": app.score.creditbridge_score if app.score else None,
                "risk_category": app.score.risk_category if app.score else None,
                "recommendation": app.score.recommendation if app.score else None,
                "repayment_probability": app.prediction.repayment_probability if app.prediction else None,
                "explanation": {
                    "top_positive_factors": app.explanation.top_positive_factors,
                    "top_negative_factors": app.explanation.top_negative_factors,
                    "feature_contributions": app.explanation.feature_contributions
                } if app.explanation else None
            }
            history.append(item)
            
        return history

db_service = DBService()
