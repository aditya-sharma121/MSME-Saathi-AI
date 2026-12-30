"""Auth & Demo Entry router."""
from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import BusinessProfile, User
from ..schemas import DemoLoginRequest, UserOut
from ..services.journey_engine import evaluate_journey_and_gaps, update_workflow_progress

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/demo-login", response_model=dict)
def demo_login(payload: DemoLoginRequest, db: Session = Depends(get_db)):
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
    return {
        "user": UserOut.model_validate(user).model_dump(),
        "default_business_id": biz.id,
        "mode": "demo_auth",
        "note": "Demo session only — no government authentication performed.",
    }


@router.get("/users", response_model=list[UserOut])
def list_users(db: Session = Depends(get_db)):
    return db.query(User).order_by(User.id.asc()).all()
