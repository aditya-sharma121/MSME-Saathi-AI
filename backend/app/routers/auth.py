"""Auth & Demo Entry router.

Demo login issues a signed demo session token ONLY for workspace isolation.
It is NOT real authentication or government identity verification.
"""
from __future__ import annotations

import uuid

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
    """Create an isolated demo workspace session.

    SECURITY:
    - Disabled when ALLOW_DEMO_LOGIN=false (default in production).
    - NEVER authenticates into or impersonates an existing user account by email.
    - If a caller supplies an email that already belongs to any existing user, returns 403.
    """
    settings = get_settings()
    if not settings.allow_demo_login:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Demo login is disabled in this environment.",
        )

    requested_email = (payload.email or "").strip().lower()
    if requested_email:
        existing = db.query(User).filter(User.email == requested_email).first()
        if existing is not None:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=(
                    "Cannot impersonate an existing account via demo login. "
                    "Leave email blank to start a fresh isolated demo workspace."
                ),
            )
        demo_email = requested_email
    else:
        demo_email = f"demo.{uuid.uuid4().hex[:10]}@demo.msmesaathi.local"

    user = User(
        name=payload.name.strip(),
        email=demo_email,
        preferred_language=payload.preferred_language,
        is_demo=True,
    )
    db.add(user)
    db.flush()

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
        "note": "Isolated demo session ONLY — NOT real or government authentication.",
    }


@router.get("/me", response_model=UserOut)
def get_me(current_user: User = Depends(get_current_user)):
    return current_user


@router.get("/users", response_model=list[UserOut])
def list_users(current_user: User = Depends(get_current_user)):
    """Protected endpoint: returns ONLY the authenticated user's own record to prevent enumeration."""
    return [current_user]
