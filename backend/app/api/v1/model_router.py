from fastapi import APIRouter, HTTPException, status
from backend.app.services.ml_service import ml_service

router = APIRouter(prefix="/model", tags=["Model Governance"])

@router.get("/metrics", summary="Get Model Performance & Comparison Metrics")
async def get_model_metrics():
    """
    Returns empirical accuracy, precision, recall, F1-score, ROC-AUC, and confusion matrix
    for all trained candidate models (Logistic Regression, Random Forest, XGBoost).
    """
    try:
        metrics = ml_service.get_model_metrics()
        return metrics
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving model metrics: {str(e)}"
        )

@router.get("/info", summary="Get Model Metadata & Feature List")
async def get_model_info():
    """
    Returns champion model metadata, algorithm name, version, predictive feature names,
    and list of protected demographic attributes excluded from model training.
    """
    try:
        info = ml_service.get_model_info()
        return info
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving model info: {str(e)}"
        )
