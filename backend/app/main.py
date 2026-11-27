import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

from fastapi import FastAPI, APIRouter
from fastapi.middleware.cors import CORSMiddleware
from backend.app.core.config import settings
from backend.app.services.ml_service import ml_service

from backend.app.api.v1.scoring_router import router as scoring_router
from backend.app.api.v1.applicant_router import router as applicant_router
from backend.app.api.v1.fairness_router import router as fairness_router
from backend.app.api.v1.model_router import router as model_router
from backend.app.api.v1.document_router import router as document_router
from backend.app.api.v1.security_router import router as security_router
from backend.app.api.v1.score_check_router import router as score_check_router
from backend.app.api.routes import router as health_router

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description=settings.DESCRIPTION,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)

# CORS middleware configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize ML Service on startup
@app.on_event("startup")
async def startup_event():
    ml_service.initialize()

# Create combined API router
api_v1_router = APIRouter()
api_v1_router.include_router(health_router)
api_v1_router.include_router(scoring_router)
api_v1_router.include_router(applicant_router)
api_v1_router.include_router(fairness_router)
api_v1_router.include_router(model_router)
api_v1_router.include_router(document_router)
api_v1_router.include_router(security_router)
api_v1_router.include_router(score_check_router)

# Mount API routers under both /api and /api/v1 for convenience
app.include_router(api_v1_router, prefix="/api")
app.include_router(api_v1_router, prefix="/api/v1")

# Root redirect / landing info
@app.get("/", tags=["System"])
async def root():
    return {
        "message": "Welcome to CreditBridge API",
        "version": settings.VERSION,
        "docs": "/docs",
        "endpoints": {
            "health": "/api/health",
            "applicants": "/api/applicants",
            "score": "/api/score",
            "fairness": "/api/fairness",
            "model_metrics": "/api/model/metrics",
            "model_info": "/api/model/info"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.app.main:app", host="0.0.0.0", port=8000, reload=True)
