"""Document Checklist router."""
from __future__ import annotations

from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import BusinessProfile, DocumentChecklistItem
from ..schemas import ChecklistItemOut, ChecklistToggleRequest
from ..services.checklist_service import sync_checklist_for_business
from ..services.journey_engine import update_workflow_progress

router = APIRouter(prefix="/checklist", tags=["Document Checklist"])


@router.get("/{business_id}", response_model=dict)
def get_checklist(business_id: int, db: Session = Depends(get_db)):
    biz = db.query(BusinessProfile).filter_by(id=business_id).first()
    if not biz:
        raise HTTPException(status_code=404, detail="Business profile not found")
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
def toggle_checklist_item(item_id: int, payload: ChecklistToggleRequest, db: Session = Depends(get_db)):
    item = db.query(DocumentChecklistItem).filter_by(id=item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Checklist item not found")
    item.is_available = payload.is_available
    if payload.user_notes is not None:
        item.user_notes = payload.user_notes
    biz = db.query(BusinessProfile).filter_by(id=item.business_id).first()
    if biz:
        update_workflow_progress(db, biz)
    db.commit()
    db.refresh(item)
    return item
