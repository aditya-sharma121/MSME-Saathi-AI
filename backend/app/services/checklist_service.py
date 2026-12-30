"""Evidence-backed Document Checklist generator.

Never classifies a document as mandatory without a verified official source reference.
Explicitly reminds users that Udyam Registration is paperless (entered online, not uploaded).
"""
from __future__ import annotations

from typing import List

from sqlalchemy.orm import Session

from ..models import BusinessProfile, DocumentChecklistItem


def sync_checklist_for_business(db: Session, biz: BusinessProfile) -> List[DocumentChecklistItem]:
    if biz.detected_journey_code == "unsupported_referral":
        # Do not invent mandatory document lists for out-of-scope statutory licences
        return db.query(DocumentChecklistItem).filter_by(business_id=biz.id).all()

    if biz.detected_journey_code == "udyam_assist":
        specs = [
            {
                "item_key": "aadhaar_uap",
                "document_name": "Aadhaar Card (Promoter / Owner)",
                "why_needed": "Primary identity reference when seeking onboarding on the Udyam Assist Platform (UAP).",
                "requirement_status": "conditional",
                "condition_note": "Confirm exact onboarding requirements with District Industries Centre (DIC) / official portal.",
                "verification_status": "verified_rule",
                "default_avail": bool(biz.has_aadhaar),
                "source_title": "Udyam Assist Platform (UAP) for Informal Micro Enterprises",
                "source_url": "https://udyamregistration.gov.in",
                "source_code": "SRC-UAP-05",
            },
            {
                "item_key": "business_activity_note",
                "document_name": "Summary of Informal Micro-Enterprise Activity & Address",
                "why_needed": "Helps DIC / facilitating agency map your enterprise activity and verify informal status.",
                "requirement_status": "recommended",
                "condition_note": "Recommended preparation note — no physical upload claim is made.",
                "verification_status": "verified_rule",
                "default_avail": bool(biz.business_activity and biz.district),
                "source_title": "Udyam Assist Platform (UAP) for Informal Micro Enterprises",
                "source_url": "https://udyamregistration.gov.in",
                "source_code": "SRC-UAP-05",
            },
        ]
    else:
        specs = [
            {
                "item_key": "aadhaar_otp",
                "document_name": "Aadhaar Number (with OTP-linked Mobile Number)",
                "why_needed": "Mandatory for online OTP authentication on udyamregistration.gov.in (no scan upload needed). Whose Aadhaar: Proprietor / Managing Partner / Karta / Authorized Signatory.",
                "requirement_status": "mandatory",
                "condition_note": None,
                "verification_status": "verified_rule",
                "default_avail": bool(biz.has_aadhaar),
                "source_title": "Aadhaar, PAN & GSTIN Rules for Udyam Registration",
                "source_url": "https://udyamregistration.gov.in",
                "source_code": "SRC-UDYAM-04",
            },
            {
                "item_key": "pan_number",
                "document_name": "PAN Number (Proprietor or Business Entity)",
                "why_needed": "Mandatory for identity verification and backend validation with Income Tax / GST systems (entered online, no file upload).",
                "requirement_status": "mandatory",
                "condition_note": "If you lack a PAN as an informal micro-enterprise, consider Udyam Assist Platform (UAP).",
                "verification_status": "verified_rule",
                "default_avail": bool(biz.has_pan),
                "source_title": "Aadhaar, PAN & GSTIN Rules for Udyam Registration",
                "source_url": "https://udyamregistration.gov.in",
                "source_code": "SRC-UDYAM-04",
            },
            {
                "item_key": "gstin_conditional",
                "document_name": "GSTIN Details (Conditional)",
                "why_needed": "Required ONLY if your enterprise is mandated to register under the CGST Act, 2017 or already possesses a GSTIN. Exempt enterprises do not need GSTIN.",
                "requirement_status": "conditional",
                "condition_note": "Exempt from GST? Mark as not required / exempt.",
                "verification_status": "verified_rule",
                "default_avail": bool(biz.has_gstin or biz.is_gst_mandatory is False),
                "source_title": "Aadhaar, PAN & GSTIN Rules for Udyam Registration",
                "source_url": "https://udyamregistration.gov.in",
                "source_code": "SRC-UDYAM-04",
            },
            {
                "item_key": "bank_ifsc",
                "document_name": "Bank Account Number & IFSC Code",
                "why_needed": "Entered directly in the official Udyam Registration online form (no cancelled cheque upload required).",
                "requirement_status": "mandatory",
                "condition_note": None,
                "verification_status": "verified_rule",
                "default_avail": bool(biz.has_bank_account),
                "source_title": "Udyam Registration Official Portal Guidelines",
                "source_url": "https://udyamregistration.gov.in",
                "source_code": "SRC-UDYAM-01",
            },
            {
                "item_key": "nic_activity",
                "document_name": "Primary / Secondary NIC Activity Description",
                "why_needed": "Required to select the right National Industrial Classification (NIC) code(s) for manufacturing or services.",
                "requirement_status": "mandatory",
                "condition_note": None,
                "verification_status": "verified_rule",
                "default_avail": bool(biz.business_activity),
                "source_title": "Udyam Registration Official Portal Guidelines",
                "source_url": "https://udyamregistration.gov.in",
                "source_code": "SRC-UDYAM-01",
            },
            {
                "item_key": "inv_turnover_info",
                "document_name": "Investment & Turnover Figures (ITR / Self-Declaration)",
                "why_needed": "Used to compute Micro/Small/Medium classification under revised S.O. 1364(E) limits (exports excluded from turnover; land/building excluded from investment).",
                "requirement_status": "mandatory",
                "condition_note": "New enterprises without prior ITR can self-declare until first ITR filing.",
                "verification_status": "verified_rule",
                "default_avail": bool(biz.investment_lakhs is not None and biz.turnover_lakhs is not None),
                "source_title": "Revised MSME Classification — Notification S.O. 1364(E)",
                "source_url": "https://pib.gov.in",
                "source_code": "SRC-MSME-03",
            },
            {
                "item_key": "unit_address_info",
                "document_name": "Official Enterprise Address & Plant/Unit Location",
                "why_needed": "Required on the Udyam form and determines your local District Industries Centre (DIC).",
                "requirement_status": "mandatory",
                "condition_note": None,
                "verification_status": "verified_rule",
                "default_avail": bool(biz.state and biz.district),
                "source_title": "Udyam Registration Official Portal Guidelines",
                "source_url": "https://udyamregistration.gov.in",
                "source_code": "SRC-UDYAM-01",
            },
        ]

    result_items: List[DocumentChecklistItem] = []
    for sp in specs:
        existing = (
            db.query(DocumentChecklistItem)
            .filter_by(business_id=biz.id, item_key=sp["item_key"])
            .first()
        )
        if existing:
            existing.document_name = sp["document_name"]
            existing.why_needed = sp["why_needed"]
            existing.requirement_status = sp["requirement_status"]
            existing.condition_note = sp["condition_note"]
            existing.verification_status = sp["verification_status"]
            existing.source_title = sp["source_title"]
            existing.source_url = sp["source_url"]
            existing.source_code = sp["source_code"]
            if sp["default_avail"] and not existing.is_available:
                existing.is_available = True
            result_items.append(existing)
        else:
            item = DocumentChecklistItem(
                business_id=biz.id,
                item_key=sp["item_key"],
                document_name=sp["document_name"],
                why_needed=sp["why_needed"],
                requirement_status=sp["requirement_status"],
                condition_note=sp["condition_note"],
                verification_status=sp["verification_status"],
                is_available=sp["default_avail"],
                source_title=sp["source_title"],
                source_url=sp["source_url"],
                source_code=sp["source_code"],
            )
            db.add(item)
            result_items.append(item)

    db.flush()
    return result_items
