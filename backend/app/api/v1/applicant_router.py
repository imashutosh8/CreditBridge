from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from typing import List, Dict, Any

from backend.app.db.session import get_db
from backend.app.schemas.credit_schema import PaginatedApplicantsSchema
from backend.app.services.applicant_service import applicant_service
from backend.app.services.db_service import db_service
from backend.app.services.ml_service import ml_service

router = APIRouter(prefix="/applicants", tags=["Applicants"])

@router.get("", response_model=PaginatedApplicantsSchema, summary="Get Paginated Applicants List")
async def get_applicants(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """Retrieves paginated list of credit applicants from MySQL database or synthetic dataset."""
    try:
        db_applicants, total = db_service.get_applicants_paginated(db, page=page, limit=limit)
        if total > 0:
            records = []
            for a in db_applicants:
                records.append({
                    "applicant_id": a.applicant_id,
                    "age": a.age,
                    "gender": a.gender,
                    "region": a.region,
                    "income_bracket": a.income_bracket,
                    "monthly_income": a.monthly_income,
                    "created_at": a.created_at.isoformat() if a.created_at else None
                })
            return {"total": total, "page": page, "limit": limit, "applicants": records}
    except Exception as e:
        print(f"DB Query Fallback: {str(e)}")
        
    return applicant_service.get_applicants(page=page, limit=limit)

@router.get("/{applicant_id}", summary="Get Single Applicant Profile")
async def get_applicant(applicant_id: str, db: Session = Depends(get_db)):
    """Retrieves detailed alternative financial profile for a single applicant."""
    try:
        db_app = db_service.get_applicant_by_applicant_id(db, applicant_id)
        if db_app:
            return {
                "applicant_id": db_app.applicant_id,
                "age": db_app.age,
                "gender": db_app.gender,
                "region": db_app.region,
                "income_bracket": db_app.income_bracket,
                "monthly_income": db_app.monthly_income,
                "created_at": db_app.created_at.isoformat() if db_app.created_at else None
            }
    except Exception as e:
        print(f"DB Query Fallback: {str(e)}")

    applicant = applicant_service.get_applicant_by_id(applicant_id)
    if not applicant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Applicant with ID '{applicant_id}' not found."
        )
    return applicant

@router.get("/{applicant_id}/history", summary="Get Applicant Historical Credit Scores")
async def get_applicant_history(applicant_id: str, db: Session = Depends(get_db)):
    """Retrieves historical credit evaluation scores, predictions, and recommendations for an applicant."""
    try:
        history = db_service.get_applicant_score_history(db, applicant_id)
        return {
            "applicant_id": applicant_id,
            "total_evaluations": len(history),
            "history": history
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving score history: {str(e)}"
        )

@router.get("/{applicant_id}/explanation", summary="Get SHAP Explanation for Applicant")
async def get_applicant_explanation(applicant_id: str):
    """Retrieves local SHAP feature attributions and positive/negative drivers for an applicant."""
    applicant = applicant_service.get_applicant_by_id(applicant_id)
    if not applicant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Applicant with ID '{applicant_id}' not found."
        )
    try:
        explanation = ml_service.get_explanation_by_applicant(applicant)
        return explanation
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error generating SHAP explanation: {str(e)}"
        )
