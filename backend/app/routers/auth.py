"""Auth & Demo Entry router.

Demo login issues a signed demo session token ONLY for workspace isolation.
It is NOT real authentication or government identity verification.
"""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from ..config import get_settings
from ..database import get_db
from ..models import BusinessProfile, User
from ..schemas import DemoLoginRequest, UserOut
from ..security import create_session_token, get_current_user
from ..services.journey_engine import evaluate_journey_and_gaps, update_workflow_progress

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/demo-login", response_model=dict)
def demo_login(payload: DemoLoginRequest, db: Session = Depends(get_db)):
    settings = get_settings()
    if not settings.allow_demo_login:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Demo login is disabled in this production environment.",
        )

    user = None
    if payload.email:
        user = db.query(User).filter_by(email=payload.email).first()
    if not user:
        user = User(
            name=payload.name,
            email=payload.email or f"demo.{abs(hash(payload.name)) % 100000}@msmesaathi.local",
            preferred_language=payload.preferred_language,
            is_demo=True,
        )
        db.add(user)
        db.flush()
    else:
        user.preferred_language = payload.preferred_language

    biz = (
        db.query(BusinessProfile)
        .filter_by(user_id=user.id)
        .order_by(BusinessProfile.id.asc())
        .first()
    )
    if not biz:
        biz = BusinessProfile(user_id=user.id, owner_name=user.name.replace(" (Demo)", ""))
        db.add(biz)
        db.flush()
        evaluate_journey_and_gaps(db, biz, "")
        update_workflow_progress(db, biz)

    db.commit()
    db.refresh(user)
    db.refresh(biz)
    token = create_session_token(user)
    return {
        "access_token": token,
        "token_type": "bearer",
        "is_demo_session": True,
        "user": UserOut.model_validate(user).model_dump(),
        "default_business_id": biz.id,
        "mode": "demo_auth",
        "note": "Demo session token ONLY — NOT real or government authentication.",
    }


@router.get("/me", response_model=UserOut)
def get_me(current_user: User = Depends(get_current_user)):
    return current_user


@router.get("/users", response_model=list[UserOut])
def list_users(current_user: User = Depends(get_current_user)):
    """Protected endpoint: returns ONLY the authenticated user's own record to prevent enumeration."""
    return [current_user]
