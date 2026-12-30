"""Business Profile, Journey Progress & Referral router."""
from __future__ import annotations

from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import BusinessProfile, ServiceJourney, User, WorkflowProgress
from ..schemas import BusinessCreateRequest, BusinessOut, BusinessUpdateRequest
from ..security import assert_business_owner, get_current_user
from ..services.checklist_service import sync_checklist_for_business
from ..services.journey_engine import evaluate_journey_and_gaps, update_workflow_progress

router = APIRouter(prefix="/businesses", tags=["Business & Journey"])


def _serialize_journey(journey: ServiceJourney | None, biz: BusinessProfile) -> dict:
    if not journey:
        return {}
    return {
        "code": journey.code,
        "title": journey.title,
        "description": journey.description,
        "authority": journey.authority,
        "official_portal_url": journey.official_portal_url,
        "status": journey.status,
        "is_supported": journey.is_supported,
        "fee_info": journey.fee_info,
        "applicable_conditions": journey.applicable_conditions,
        "next_steps": journey.next_steps,
        "escalation_guidance": journey.escalation_guidance,
        "source_code": journey.source_code,
        "confidence": biz.journey_confidence,
        "reason": biz.journey_reason,
        "msme_classification": biz.msme_classification,
        "unresolved_questions": biz.unresolved_questions or [],
        "escalation_needed": biz.escalation_needed,
        "escalation_reason": biz.escalation_reason,
    }


def _serialize_progress(prog: WorkflowProgress | None) -> dict:
    if not prog:
        return {"current_step": 1, "completion_percent": 10, "step_statuses": {}, "next_recommended_action": "Start by describing your business."}
    return {
        "current_step": prog.current_step,
        "completion_percent": prog.completion_percent,
        "step_statuses": prog.step_statuses,
        "next_recommended_action": prog.next_recommended_action,
    }


@router.get("/user/{user_id}", response_model=List[BusinessOut])
def list_user_businesses(
    user_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Forbidden: cannot list another user's businesses.")
    return db.query(BusinessProfile).filter_by(user_id=current_user.id).order_by(BusinessProfile.updated_at.desc()).all()


@router.post("", response_model=BusinessOut)
def create_business(
    payload: BusinessCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if payload.user_id and payload.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Forbidden: cannot create a business for another user.")
    biz = BusinessProfile(
        user_id=current_user.id,
        business_name=payload.business_name,
        owner_name=payload.owner_name or current_user.name.replace(" (Demo)", ""),
    )
    db.add(biz)
    db.flush()
    evaluate_journey_and_gaps(db, biz, "")
    sync_checklist_for_business(db, biz)
    update_workflow_progress(db, biz)
    db.commit()
    db.refresh(biz)
    return biz


@router.get("/{business_id}", response_model=dict)
def get_business_overview(
    business_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    biz = assert_business_owner(db, business_id, current_user)
    journey = db.query(ServiceJourney).filter_by(code=biz.detected_journey_code).first()
    prog = db.query(WorkflowProgress).filter_by(business_id=biz.id).first()
    ready_docs = sum(1 for c in biz.checklist_items if c.is_available)
    total_docs = len(biz.checklist_items)
    latest_msg = None
    if biz.conversations:
        last_conv = sorted(biz.conversations, key=lambda c: c.id)[-1]
        if last_conv.messages:
            lm = last_conv.messages[-1]
            latest_msg = {
                "role": lm.role,
                "content": lm.content,
                "language": lm.language,
                "provider_mode": lm.provider_mode,
                "created_at": lm.created_at.isoformat(),
            }
    return {
        "business": BusinessOut.model_validate(biz).model_dump(),
        "journey": _serialize_journey(journey, biz),
        "progress": _serialize_progress(prog),
        "document_readiness": {"ready": ready_docs, "total": total_docs},
        "missing_mandatory_count": sum(1 for m in (biz.missing_fields or []) if m.get("is_mandatory")),
        "latest_interaction": latest_msg,
    }


@router.patch("/{business_id}", response_model=dict)
def update_business(
    business_id: int,
    payload: BusinessUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    biz = assert_business_owner(db, business_id, current_user)

    updates = payload.model_dump(exclude_unset=True)
    # Never store full Aadhaar number; keep last 4 digits only
    if "aadhaar_last4" in updates and updates["aadhaar_last4"]:
        digits = "".join(ch for ch in str(updates["aadhaar_last4"]) if ch.isdigit())
        updates["aadhaar_last4"] = digits[-4:] if digits else None
    for k, v in updates.items():
        setattr(biz, k, v)

    journey, _, _ = evaluate_journey_and_gaps(db, biz, "")
    sync_checklist_for_business(db, biz)
    prog = update_workflow_progress(db, biz)
    db.commit()
    db.refresh(biz)
    return {
        "business": BusinessOut.model_validate(biz).model_dump(),
        "journey": _serialize_journey(journey, biz),
        "progress": _serialize_progress(prog),
    }


@router.get("/{business_id}/referral", response_model=dict)
def get_referral_guidance(
    business_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    biz = assert_business_owner(db, business_id, current_user)
    journey = db.query(ServiceJourney).filter_by(code=biz.detected_journey_code).first()
    return {
        "journey_code": biz.detected_journey_code,
        "journey_title": journey.title if journey else "Udyam Registration [PROVISIONAL]",
        "escalation_needed": biz.escalation_needed,
        "escalation_reason": biz.escalation_reason,
        "unresolved_requirements": biz.unresolved_questions or [],
        "out_of_scope_requests": biz.out_of_scope_requests or [],
        "official_portals": [
            {
                "name": "Udyam Registration Official Portal (FREE)",
                "url": "https://udyamregistration.gov.in",
                "authority": "Ministry of MSME, Government of India",
                "purpose": "Submit free, paperless MSME registration or verify Udyam details directly.",
            },
            {
                "name": "MSME CHAMPIONS Grievance & Handholding Portal",
                "url": "https://champions.gov.in",
                "authority": "Ministry of MSME, Government of India",
                "purpose": "Report Aadhaar/PAN/GSTIN mismatch, technical issues, or request DIC handholding.",
            },
            {
                "name": "CHAMPIONS Grievance Status Tracker",
                "url": "https://champions.gov.in/MyMsme/grievance/grievance_status-new.aspx",
                "authority": "Ministry of MSME, Government of India",
                "purpose": "Track status of submitted grievances.",
            },
            {
                "name": "Ministry of MSME Official Website",
                "url": "https://www.msme.gov.in",
                "authority": "Ministry of MSME, Government of India",
                "purpose": "Official notifications, Gazette rules, and schemes.",
            },
        ],
        "local_help_channel": {
            "authority": f"District Industries Centre (DIC), {biz.district or '[Your District]'}, {biz.state or '[Your State]'}",
            "note": "Contact your local DIC for in-person handholding or informal enterprise (UAP) guidance. Exact street addresses and phone numbers are intentionally not fabricated here — verify via https://champions.gov.in or your state industries portal.",
        },
        "next_steps": journey.next_steps if journey else [],
        "disclaimer": "MSME Saathi AI does NOT submit applications to the government. Always verify details and complete registration directly on official .gov.in portals.",
    }
