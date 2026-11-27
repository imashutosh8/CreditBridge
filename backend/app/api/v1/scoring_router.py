from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.app.db.session import get_db
from backend.app.schemas.credit_schema import ApplicantInputSchema, ScoreResponseSchema
from backend.app.services.ml_service import ml_service
from backend.app.services.db_service import db_service

router = APIRouter(tags=["Scoring"])

@router.post("/score", response_model=ScoreResponseSchema, summary="Calculate CreditBridge Score, SHAP Explanation & Persist Record")
async def score_applicant(applicant: ApplicantInputSchema, db: Session = Depends(get_db)):
    """
    Submits alternative financial signals for an applicant, predicts repayment probability,
    maps it to a 300–900 CreditBridge Score, returns SHAP explanation, and persists the transaction
    (Applicant, Application, Prediction, Score, Explanation) into the database.
    """
    try:
        payload = applicant.model_dump()
        
        # 1. Compute ML score and SHAP explanation
        score_res = ml_service.score_and_explain(payload)
        
        # 2. Persist to Database if DB session is active
        try:
            applicant_obj = db_service.create_or_get_applicant(db, payload)
            application_obj = db_service.create_application(db, applicant_obj.id, payload)
            db_service.save_prediction_score_explanation(db, application_obj.id, score_res)
        except Exception as db_err:
            # Fallback if DB connection is unavailable in lightweight mode
            print(f"Database Persistence Warning: {str(db_err)}")
            db.rollback()
            
        return score_res
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error evaluating credit score: {str(e)}"
        )
