"""Mock Application Generator & PDF Draft router."""
from __future__ import annotations

import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import BusinessProfile, MockApplication
from ..schemas import MockApplicationOut, MockApplicationUpdateRequest
from ..services.application_validator import validate_mock_application_data
from ..services.journey_engine import classify_msme, update_workflow_progress
from ..services.pdf_service import generate_mock_application_pdf

router = APIRouter(prefix="/applications", tags=["Mock Application & PDF"])


def _build_prefill(biz: BusinessProfile) -> dict:
    return {
        "business_name": biz.business_name or "",
        "owner_name": biz.owner_name or "",
        "business_type": biz.business_type or "",
        "entity_constitution": biz.entity_constitution or "",
        "state": biz.state or "",
        "district": biz.district or "",
        "pin_code": biz.pin_code or "",
        "business_activity": biz.business_activity or "",
        "nic_category_hint": biz.nic_category_hint or "",
        "investment_lakhs": biz.investment_lakhs,
        "turnover_lakhs": biz.turnover_lakhs,
        "employee_count": biz.employee_count,
        "has_aadhaar": biz.has_aadhaar,
        "has_pan": biz.has_pan,
        "has_gstin": biz.has_gstin,
        "aadhaar_last4": biz.aadhaar_last4 or "",
        "pan_masked_or_draft": biz.pan_masked_or_draft or "",
        "gstin_draft": biz.gstin_draft or "",
        "bank_ifsc": biz.bank_ifsc or "",
        "bank_account_last4": biz.bank_account_last4 or "",
        "commencement_date": biz.commencement_date or "",
        "social_category": biz.social_category or "Prefer not to say",
    }


@router.get("/business/{business_id}", response_model=MockApplicationOut)
def get_or_generate_mock_application(business_id: int, db: Session = Depends(get_db)):
    biz = db.query(BusinessProfile).filter_by(id=business_id).first()
    if not biz:
        raise HTTPException(status_code=404, detail="Business profile not found")

    app_rec = (
        db.query(MockApplication)
        .filter_by(business_id=biz.id)
        .order_by(MockApplication.id.desc())
        .first()
    )
    if not app_rec:
        fd = _build_prefill(biz)
        errs, miss, is_valid = validate_mock_application_data(fd)
        app_rec = MockApplication(
            business_id=biz.id,
            reference_code=f"MOCK-UDY-{uuid.uuid4().hex[:8].upper()}",
            journey_code=biz.detected_journey_code or "udyam_registration",
            submission_status="MOCK_DRAFT_NOT_SUBMITTED",
            form_data=fd,
            missing_required_fields=miss,
            validation_errors=errs,
            is_valid=is_valid,
        )
        db.add(app_rec)
        db.flush()
        update_workflow_progress(db, biz)
        db.commit()
        db.refresh(app_rec)
    return app_rec


@router.post("/business/{business_id}/sync", response_model=MockApplicationOut)
def sync_from_profile(business_id: int, db: Session = Depends(get_db)):
    biz = db.query(BusinessProfile).filter_by(id=business_id).first()
    if not biz:
        raise HTTPException(status_code=404, detail="Business profile not found")
    app_rec = (
        db.query(MockApplication)
        .filter_by(business_id=biz.id)
        .order_by(MockApplication.id.desc())
        .first()
    )
    fd = _build_prefill(biz)
    if app_rec and app_rec.form_data:
        for k, v in app_rec.form_data.items():
            if fd.get(k) in (None, "") and v not in (None, ""):
                fd[k] = v
    errs, miss, is_valid = validate_mock_application_data(fd)
    if not app_rec:
        app_rec = MockApplication(
            business_id=biz.id,
            reference_code=f"MOCK-UDY-{uuid.uuid4().hex[:8].upper()}",
            journey_code=biz.detected_journey_code or "udyam_registration",
            submission_status="MOCK_DRAFT_NOT_SUBMITTED",
        )
        db.add(app_rec)
    app_rec.form_data = fd
    app_rec.journey_code = biz.detected_journey_code or "udyam_registration"
    app_rec.missing_required_fields = miss
    app_rec.validation_errors = errs
    app_rec.is_valid = is_valid
    app_rec.submission_status = "MOCK_DRAFT_NOT_SUBMITTED"
    db.flush()
    update_workflow_progress(db, biz)
    db.commit()
    db.refresh(app_rec)
    return app_rec


@router.put("/{application_id}", response_model=MockApplicationOut)
def update_mock_application(application_id: int, payload: MockApplicationUpdateRequest, db: Session = Depends(get_db)):
    app_rec = db.query(MockApplication).filter_by(id=application_id).first()
    if not app_rec:
        raise HTTPException(status_code=404, detail="Mock application not found")
    biz = db.query(BusinessProfile).filter_by(id=app_rec.business_id).first()

    fd = dict(payload.form_data or {})
    # Privacy guardrail: never persist full Aadhaar
    if fd.get("aadhaar_last4"):
        digits = "".join(ch for ch in str(fd["aadhaar_last4"]) if ch.isdigit())
        fd["aadhaar_last4"] = digits[-4:] if digits else ""
    if fd.get("pan_masked_or_draft"):
        fd["pan_masked_or_draft"] = str(fd["pan_masked_or_draft"]).strip().upper()
    if fd.get("bank_ifsc"):
        fd["bank_ifsc"] = str(fd["bank_ifsc"]).strip().upper()
    if fd.get("gstin_draft"):
        fd["gstin_draft"] = str(fd["gstin_draft"]).strip().upper()

    errs, miss, is_valid = validate_mock_application_data(fd)
    app_rec.form_data = fd
    app_rec.missing_required_fields = miss
    app_rec.validation_errors = errs
    app_rec.is_valid = is_valid
    app_rec.submission_status = "MOCK_DRAFT_NOT_SUBMITTED"

    if biz:
        for f in ("business_name", "owner_name", "business_type", "entity_constitution", "state", "district", "pin_code", "business_activity", "bank_ifsc", "aadhaar_last4", "pan_masked_or_draft", "gstin_draft", "commencement_date", "social_category"):
            if f in fd and fd[f] not in (None, ""):
                setattr(biz, f, fd[f])
        try:
            if fd.get("investment_lakhs") not in (None, ""):
                biz.investment_lakhs = float(fd["investment_lakhs"])
            if fd.get("turnover_lakhs") not in (None, ""):
                biz.turnover_lakhs = float(fd["turnover_lakhs"])
            if fd.get("employee_count") not in (None, ""):
                biz.employee_count = int(fd["employee_count"])
        except (ValueError, TypeError):
            pass
        biz.msme_classification, _ = classify_msme(biz.investment_lakhs, biz.turnover_lakhs)
        update_workflow_progress(db, biz)

    db.commit()
    db.refresh(app_rec)
    return app_rec


@router.get("/{application_id}/pdf")
def download_mock_application_pdf(application_id: int, db: Session = Depends(get_db)):
    app_rec = db.query(MockApplication).filter_by(id=application_id).first()
    if not app_rec:
        raise HTTPException(status_code=404, detail="Mock application not found")
    biz = db.query(BusinessProfile).filter_by(id=app_rec.business_id).first()
    pdf_bytes = generate_mock_application_pdf(app_rec, biz)
    app_rec.pdf_generated_at = datetime.now(timezone.utc)
    db.commit()
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="{app_rec.reference_code}_MOCK_DRAFT.pdf"',
            "X-Submission-Status": "MOCK_DRAFT_NOT_SUBMITTED",
        },
    )
