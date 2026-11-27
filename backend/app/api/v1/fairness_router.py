from fastapi import APIRouter, HTTPException, status
from backend.app.services.ml_service import ml_service

router = APIRouter(prefix="/fairness", tags=["Fairness & Responsible-AI"])

@router.get("", summary="Get Fairlearn Algorithmic Fairness Audit Report")
async def get_fairness_report():
    """
    Returns full Fairlearn demographic parity, equal opportunity, and disparate impact audit metrics
    across gender, region, and income bracket demographic groups.
    """
    try:
        report = ml_service.get_fairness_report()
        return report
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving fairness report: {str(e)}"
        )
