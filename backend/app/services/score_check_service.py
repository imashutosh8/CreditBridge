"""
Score Check Service — Lightweight JSON-file based persistence.
Stores user registrations and score check history in data/score_checks.json.
No database connection required.
"""
import json
import hashlib
import os
import datetime
from pathlib import Path
from typing import Optional, List, Dict, Any
from threading import Lock

# Path to the JSON data store — resolve from project root (CreditScore/)
_DATA_FILE = Path(__file__).parent.parent.parent.parent / "data" / "score_checks.json"
_lock = Lock()


def _load() -> Dict[str, Any]:
    """Load the JSON store from disk. Returns {'users': {}, 'checks': []}."""
    if not _DATA_FILE.exists():
        _DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
        return {"users": {}, "checks": []}
    try:
        with open(_DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            if "users" not in data:
                data["users"] = {}
            if "checks" not in data:
                data["checks"] = []
            return data
    except (json.JSONDecodeError, IOError):
        return {"users": {}, "checks": []}


def _save(data: Dict[str, Any]) -> None:
    """Persist the JSON store to disk."""
    _DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(_DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def _hash_pin(pin: str) -> str:
    """SHA-256 hash the PIN for storage."""
    return hashlib.sha256(pin.encode()).hexdigest()


def _now_ist() -> str:
    """Return current UTC time as ISO string (frontend will localize to IST)."""
    return datetime.datetime.utcnow().isoformat() + "Z"


class ScoreCheckService:

    def register_user(
        self,
        name: str,
        phone: str,
        pin: str,
        email: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Register a new user with phone + PIN.
        If phone already exists, verify the PIN matches (re-login).
        Returns {'success': bool, 'message': str, 'user': {...}}
        """
        with _lock:
            data = _load()
            pin_hash = _hash_pin(pin)

            if phone in data["users"]:
                existing = data["users"][phone]
                if existing["pin_hash"] != pin_hash:
                    return {
                        "success": False,
                        "message": "Phone number already registered with a different PIN. Please use your existing PIN to log in."
                    }
                # Already registered, same PIN — treat as login
                return {
                    "success": True,
                    "message": "Welcome back! Logged in successfully.",
                    "user": {
                        "name": existing["name"],
                        "phone": phone,
                        "email": existing.get("email"),
                        "registered_at": existing["registered_at"]
                    }
                }

            # New user
            user_record = {
                "name": name,
                "phone": phone,
                "email": email,
                "pin_hash": pin_hash,
                "registered_at": _now_ist()
            }
            data["users"][phone] = user_record
            _save(data)

            return {
                "success": True,
                "message": "Registered successfully. You can now upload your documents.",
                "user": {
                    "name": name,
                    "phone": phone,
                    "email": email,
                    "registered_at": user_record["registered_at"]
                }
            }

    def authenticate(self, phone: str, pin: str) -> Optional[Dict[str, Any]]:
        """
        Verify phone + PIN.
        Returns user dict (without pin_hash) or None if not found / wrong PIN.
        """
        with _lock:
            data = _load()
            user = data["users"].get(phone)
            if not user:
                return None
            if user["pin_hash"] != _hash_pin(pin):
                return None
            return {
                "name": user["name"],
                "phone": phone,
                "email": user.get("email"),
                "registered_at": user["registered_at"]
            }

    def save_score_check(
        self,
        phone: str,
        creditbridge_score: int,
        risk_category: str,
        repayment_probability: float,
        documents_count: int = 0,
        applicant_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Persist a score check record tied to the given phone number.
        Returns the saved check record.
        """
        with _lock:
            data = _load()
            user = data["users"].get(phone)
            name = user["name"] if user else "Unknown"
            email = user.get("email") if user else None

            check = {
                "id": f"CHK_{len(data['checks']) + 1:05d}",
                "phone": phone,
                "name": name,
                "email": email,
                "applicant_id": applicant_id,
                "creditbridge_score": creditbridge_score,
                "risk_category": risk_category,
                "repayment_probability": repayment_probability,
                "documents_count": documents_count,
                "checked_at": _now_ist()
            }
            data["checks"].append(check)
            _save(data)
            return check

    def get_user_history(self, phone: str) -> List[Dict[str, Any]]:
        """Return all score checks for a given phone, newest first."""
        with _lock:
            data = _load()
            user_checks = [c for c in data["checks"] if c["phone"] == phone]
            return sorted(user_checks, key=lambda c: c["checked_at"], reverse=True)

    def get_all_checks(self, page: int = 1, limit: int = 50) -> Dict[str, Any]:
        """Return paginated score checks for the lender console, newest first."""
        with _lock:
            data = _load()
            all_checks = sorted(data["checks"], key=lambda c: c["checked_at"], reverse=True)
            total = len(all_checks)
            start = (page - 1) * limit
            end = start + limit
            return {
                "total": total,
                "page": page,
                "limit": limit,
                "checks": all_checks[start:end]
            }

    def get_all_users(self) -> List[Dict[str, Any]]:
        """Return all registered users (without PIN hashes) for lender console."""
        with _lock:
            data = _load()
            return [
                {
                    "name": u["name"],
                    "phone": phone,
                    "email": u.get("email"),
                    "registered_at": u["registered_at"]
                }
                for phone, u in data["users"].items()
            ]


score_check_service = ScoreCheckService()
