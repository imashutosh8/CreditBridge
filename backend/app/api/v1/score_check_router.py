from fastapi import APIRouter, HTTPException, status, Query
from pydantic import BaseModel, Field
from typing import Optional

from backend.app.services.score_check_service import score_check_service

router = APIRouter(prefix="/score-checks", tags=["Score Check Logs"])


# ── Request / Response schemas ───────────────────────────────────────────────

class RegisterRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    phone: str = Field(..., min_length=7, max_length=20)
    pin: str = Field(..., min_length=4, max_length=10)
    email: Optional[str] = Field(None, max_length=200)


class LoginRequest(BaseModel):
    phone: str
    pin: str


class SaveCheckRequest(BaseModel):
    phone: str
    pin: str
    creditbridge_score: int
    risk_category: str
    repayment_probability: float
    documents_count: int = 0
    applicant_id: Optional[str] = None


# ── Endpoints ─────────────────────────────────────────────────────────────────

@router.post("/register", summary="Register or log in a user with phone + PIN")
async def register_user(body: RegisterRequest):
    """
    Register a new user. If the phone is already registered with the same PIN,
    treats it as a login. Returns user info on success.
    """
    result = score_check_service.register_user(
        name=body.name,
        phone=body.phone,
        pin=body.pin,
        email=body.email
    )
    if not result["success"]:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=result["message"]
        )
    return result


@router.post("/login", summary="Authenticate user with phone + PIN")
async def login_user(body: LoginRequest):
    """Verify phone + PIN, return user profile if correct."""
    user = score_check_service.authenticate(body.phone, body.pin)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid phone number or PIN. Please try again."
        )
    return {"success": True, "user": user}


@router.post("/save", summary="Save a score check for a registered user")
async def save_score_check(body: SaveCheckRequest):
    """
    Persist a score check event. Requires valid phone + PIN.
    Called automatically from the result page after a score is computed.
    """
    # Authenticate before saving
    user = score_check_service.authenticate(body.phone, body.pin)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials. Cannot save score check."
        )
    check = score_check_service.save_score_check(
        phone=body.phone,
        creditbridge_score=body.creditbridge_score,
        risk_category=body.risk_category,
        repayment_probability=body.repayment_probability,
        documents_count=body.documents_count,
        applicant_id=body.applicant_id
    )
    return {"success": True, "check": check}


@router.get("", summary="List all score checks (Lender Console)")
async def get_all_score_checks(
    page: int = Query(1, ge=1),
    limit: int = Query(50, ge=1, le=200)
):
    """Paginated list of all score check events. For the lender console."""
    return score_check_service.get_all_checks(page=page, limit=limit)


@router.get("/users", summary="List all registered users (Lender Console)")
async def get_all_users():
    """Returns all registered users without PINs. For the lender console."""
    users = score_check_service.get_all_users()
    return {"total": len(users), "users": users}


@router.post("/history", summary="Get score check history for a user")
async def get_user_history(body: LoginRequest):
    """
    Returns all past score checks for the authenticated user.
    Requires phone + PIN.
    """
    user = score_check_service.authenticate(body.phone, body.pin)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid phone number or PIN."
        )
    history = score_check_service.get_user_history(body.phone)
    return {
        "user": user,
        "total": len(history),
        "history": history
    }
