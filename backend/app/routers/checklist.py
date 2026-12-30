"""Document Checklist router."""
from __future__ import annotations

from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import BusinessProfile, DocumentChecklistItem, User
from ..schemas import ChecklistItemOut, ChecklistToggleRequest
from ..security import assert_business_owner, assert_checklist_owner, get_current_user
from ..services.checklist_service import sync_checklist_for_business
from ..services.journey_engine import update_workflow_progress

router = APIRouter(prefix="/checklist", tags=["Document Checklist"])


@router.get("/{business_id}", response_model=dict)
def get_checklist(
    business_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    biz = assert_business_owner(db, business_id, current_user)
    items = sync_checklist_for_business(db, biz)
    db.commit()
    ready = sum(1 for i in items if i.is_available)
    return {
        "business_id": business_id,
        "journey_code": biz.detected_journey_code,
        "is_paperless_note": "Standard Udyam Registration is 100% paperless — details are entered and validated online rather than uploaded as scanned files [SRC-UDYAM-01].",
        "ready_count": ready,
        "total_count": len(items),
        "items": [ChecklistItemOut.model_validate(i).model_dump() for i in items],
    }


@router.patch("/{item_id}", response_model=ChecklistItemOut)
def toggle_checklist_item(
    item_id: int,
    payload: ChecklistToggleRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    item = assert_checklist_owner(db, item_id, current_user)
    item.is_available = payload.is_available
    if payload.user_notes is not None:
        item.user_notes = payload.user_notes
    biz = db.query(BusinessProfile).filter_by(id=item.business_id).first()
    if biz:
        update_workflow_progress(db, biz)
    db.commit()
    db.refresh(item)
    return item
