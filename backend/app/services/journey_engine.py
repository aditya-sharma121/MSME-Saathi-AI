"""Transparent journey detection, MSME classifier (S.O. 1364(E)), missing-info checker, and grounded responder."""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

from sqlalchemy.orm import Session

from ..models import BusinessProfile, JourneyRequirement, ServiceJourney, WorkflowProgress


# Revised MSME Classification Limits (Notification S.O. 1364(E), dated 21 March 2025, effective 1 April 2025)
# Stored in INR Lakhs (1 Crore = 100 Lakhs)
MSME_LIMITS = {
    "Micro": {"inv_lakhs": 250.0, "to_lakhs": 1000.0},
    "Small": {"inv_lakhs": 2500.0, "to_lakhs": 10000.0},
    "Medium": {"inv_lakhs": 12500.0, "to_lakhs": 50000.0},
}


def classify_msme(investment_lakhs: Optional[float], turnover_lakhs: Optional[float]) -> Tuple[str, str]:
    """Classify enterprise using composite criteria (S.O. 1364(E)). Takes the HIGHER tier."""
    if investment_lakhs is None and turnover_lakhs is None:
        return "Pending", "Investment and turnover are needed to determine Micro/Small/Medium status."

    tiers = ["Micro", "Small", "Medium", "Exceeds MSME"]

    def tier_for(val: Optional[float], key: str) -> int:
        if val is None:
            return -1
        if val <= MSME_LIMITS["Micro"][key]:
            return 0
        if val <= MSME_LIMITS["Small"][key]:
            return 1
        if val <= MSME_LIMITS["Medium"][key]:
            return 2
        return 3

    inv_tier = tier_for(investment_lakhs, "inv_lakhs")
    to_tier = tier_for(turnover_lakhs, "to_lakhs")
    final_idx = max(inv_tier, to_tier)
    if final_idx < 0:
        return "Pending", "Provide investment and turnover to verify classification."

    label = tiers[final_idx]
    inv_str = f"₹{investment_lakhs:.2f} Lakh" if investment_lakhs is not None else "Not provided"
    to_str = f"₹{turnover_lakhs:.2f} Lakh" if turnover_lakhs is not None else "Not provided"

    if label == "Exceeds MSME":
        return label, (
            f"Investment ({inv_str}) or Turnover ({to_str}) exceeds Medium limits "
            "(₹125 Cr / ₹12,500 Lakh investment or ₹500 Cr / ₹50,000 Lakh turnover) under S.O. 1364(E)."
        )
    if investment_lakhs is None or turnover_lakhs is None:
        return f"Provisional {label}", (
            f"Based on partial input (Investment: {inv_str}, Turnover: {to_str}), provisional tier is {label}. "
            "Both figures are needed to confirm under composite criteria (S.O. 1364(E))."
        )
    return label, (
        f"Composite check under S.O. 1364(E) (w.e.f. 1 April 2025): Investment {inv_str} & Turnover {to_str} → {label} Enterprise."
    )


def apply_extracted_fields(biz: BusinessProfile, extracted: Dict[str, Any]) -> Dict[str, Any]:
    """Merge newly extracted fields onto BusinessProfile without inventing or wiping existing values."""
    applied: Dict[str, Any] = {}
    direct_fields = [
        "business_name", "business_type", "entity_constitution", "state", "district",
        "business_activity", "nic_category_hint", "investment_lakhs", "turnover_lakhs",
        "employee_count", "has_aadhaar", "has_pan", "has_gstin", "is_gst_mandatory",
        "has_bank_account", "registration_requirement",
    ]
    for f in direct_fields:
        if f in extracted and extracted[f] is not None:
            setattr(biz, f, extracted[f])
            applied[f] = extracted[f]

    if extracted.get("out_of_scope_requests"):
        existing_oos = list(biz.out_of_scope_requests or [])
        for req in extracted["out_of_scope_requests"]:
            if req not in existing_oos:
                existing_oos.append(req)
        biz.out_of_scope_requests = existing_oos
        applied["out_of_scope_requests"] = extracted["out_of_scope_requests"]

    if extracted.get("has_portal_issue"):
        biz.escalation_needed = True
        biz.escalation_reason = (
            "Reported portal error, database mismatch, or grievance. Route to District Industries Centre (DIC) "
            "or MSME CHAMPIONS portal (https://champions.gov.in)."
        )
        applied["has_portal_issue"] = True

    return applied


def evaluate_journey_and_gaps(
    db: Session,
    biz: BusinessProfile,
    user_message: str = "",
) -> Tuple[ServiceJourney, List[Dict[str, Any]], List[str]]:
    """Transparently detect journey, classify MSME, and identify missing fields."""
    cls_label, cls_note = classify_msme(biz.investment_lakhs, biz.turnover_lakhs)
    biz.msme_classification = cls_label

    out_of_scope = list(biz.out_of_scope_requests or [])
    lower_msg = user_message.lower()
    explicitly_only_oos = bool(out_of_scope) and not any(
        w in lower_msg for w in ["udyam", "msme", "उद्यम"]
    ) and biz.business_type is None and not biz.detected_journey_code == "udyam_registration"

    # Transparent journey selection rules
    if cls_label == "Exceeds MSME":
        journey_code = "unsupported_referral"
        confidence = 0.95
        reason = cls_note + " Therefore standard MSME Udyam Registration does not apply."
        biz.escalation_needed = True
        biz.escalation_reason = "Enterprise exceeds MSME composite limits under Notification S.O. 1364(E)."
    elif biz.has_pan is False and (biz.investment_lakhs is None or biz.investment_lakhs <= 250.0):
        journey_code = "udyam_assist"
        confidence = 0.88
        reason = (
            "You indicated you do not currently have a PAN card. Standard Udyam Registration requires PAN validation, "
            "so the official alternative pathway for informal micro-enterprises is the Udyam Assist Platform (UAP)."
        )
        biz.escalation_needed = True
        biz.escalation_reason = "Missing PAN card — verify eligibility for Udyam Assist Platform (UAP) via DIC or official portal."
    elif explicitly_only_oos and not any(w in lower_msg for w in ["udyam", "msme", "उद्यम"]):
        journey_code = "unsupported_referral"
        confidence = 0.90
        reason = (
            f"Your request mentions statutory licence(s) outside the Udyam Registration journey: {', '.join(out_of_scope)}. "
            "This assistant will not fabricate fees or documents for those approvals and routes you to official referral guidance."
        )
        biz.escalation_needed = True
        biz.escalation_reason = f"Out-of-scope licence requested: {', '.join(out_of_scope)}."
    else:
        journey_code = "udyam_registration"
        confidence = 0.92 if (biz.business_type or biz.state or biz.business_activity) else 0.72
        reason = (
            "Matched candidate journey: Udyam Registration (PROVISIONAL pending organiser confirmation). "
            f"{cls_note}"
        )
        if out_of_scope:
            biz.escalation_needed = True
            biz.escalation_reason = (
                f"In addition to Udyam Registration, you asked about {', '.join(out_of_scope)}, "
                "which must be verified on its respective official .gov.in authority portal."
            )

    journey = db.query(ServiceJourney).filter_by(code=journey_code).first()
    if not journey:
        journey = db.query(ServiceJourney).first()

    biz.detected_journey_code = journey.code
    biz.journey_confidence = confidence
    biz.journey_reason = reason

    # Inspect missing required / conditional fields
    reqs = (
        db.query(JourneyRequirement)
        .filter_by(journey_id=journey.id)
        .order_by(JourneyRequirement.sort_order.asc())
        .all()
    )
    missing: List[Dict[str, Any]] = []
    available: List[str] = []
    unresolved: List[str] = []

    for r in reqs:
        val = getattr(biz, r.field_key, None)
        is_present = val is not None and val != ""
        if is_present:
            available.append(r.field_key)
        else:
            missing.append(
                {
                    "field_key": r.field_key,
                    "label": r.label,
                    "category": r.category,
                    "is_mandatory": r.is_mandatory,
                    "condition_note": r.condition_note,
                    "why_needed": r.why_needed,
                    "question_en": r.question_en,
                    "question_hi": r.question_hi,
                    "question_hinglish": r.question_hinglish,
                    "source_code": r.source_code,
                }
            )
            if r.is_mandatory:
                unresolved.append(f"Missing: {r.label}")

    if biz.business_type == "trading":
        unresolved.append("Trading business detected — verify eligible retail/wholesale NIC activity scope on udyamregistration.gov.in.")
    if out_of_scope:
        unresolved.append(f"Outside Udyam scope (verify separately): {', '.join(out_of_scope)}")
    if biz.has_aadhaar is False:
        unresolved.append("Aadhaar is mandatory for standard Udyam OTP verification; confirm Aadhaar readiness before applying.")
        biz.escalation_needed = True
        biz.escalation_reason = "Aadhaar card is required for OTP verification on udyamregistration.gov.in."

    biz.missing_fields = missing
    biz.available_fields = available
    biz.unresolved_questions = unresolved
    return journey, missing, unresolved


def pick_next_question(
    missing: List[Dict[str, Any]],
    asked_keys: List[str],
    language: str,
) -> Tuple[Optional[str], Optional[str]]:
    """Choose the highest-priority missing field not needlessly repeated."""
    if not missing:
        return None, None

    # Prefer mandatory fields first, and prefer fields not yet asked
    mandatory = [m for m in missing if m.get("is_mandatory")]
    pool = mandatory if mandatory else missing

    unasked = [m for m in pool if m["field_key"] not in asked_keys]
    chosen = unasked[0] if unasked else pool[0]

    q_key = {"hi": "question_hi", "hinglish": "question_hinglish"}.get(language, "question_en")
    q_text = chosen.get(q_key) or chosen.get("question_en")
    return chosen["field_key"], q_text


def update_workflow_progress(db: Session, biz: BusinessProfile) -> WorkflowProgress:
    checklist_items = biz.checklist_items or []
    ready_docs = sum(1 for c in checklist_items if c.is_available)
    total_docs = len(checklist_items)

    missing_mandatory = [m for m in (biz.missing_fields or []) if m.get("is_mandatory")]
    has_profile_basics = bool(biz.business_type or biz.business_activity or biz.state)
    has_journey = bool(biz.detected_journey_code)
    has_all_mandatory = len(missing_mandatory) == 0 and biz.detected_journey_code != "unsupported_referral"
    has_mock_app = len(biz.mock_applications or []) > 0
    has_valid_app = any(a.is_valid for a in (biz.mock_applications or []))

    step_statuses = {
        "understand_business": "done" if has_profile_basics else "in_progress",
        "journey_detection": "done" if has_journey else "pending",
        "collect_missing_info": "done" if has_all_mandatory else ("in_progress" if has_profile_basics else "pending"),
        "document_checklist": "done" if (total_docs > 0 and ready_docs == total_docs) else ("in_progress" if total_docs > 0 else "pending"),
        "mock_application": "done" if has_valid_app else ("in_progress" if has_mock_app else "pending"),
        "official_referral": "done" if (has_valid_app or biz.escalation_needed) else "pending",
    }

    score = 10
    if has_profile_basics:
        score += 20
    if has_journey:
        score += 15
    if has_all_mandatory:
        score += 20
    elif biz.available_fields:
        score += min(15, len(biz.available_fields) * 2)
    if total_docs > 0:
        score += round((ready_docs / total_docs) * 15)
    if has_mock_app:
        score += 10
    if has_valid_app:
        score += 10
    score = min(100, score)

    if not has_profile_basics:
        current_step = 1
        next_action = "Describe your business idea, location, and registration need using Voice or Text."
    elif biz.detected_journey_code == "unsupported_referral":
        current_step = 6
        next_action = "Review the Referral & Escalation page for official authority guidance (outside Udyam scope)."
    elif missing_mandatory:
        current_step = 3
        next_action = f"Provide {len(missing_mandatory)} remaining required detail(s) in Voice Assistant or Business Profile."
    elif total_docs > 0 and ready_docs < total_docs:
        current_step = 4
        next_action = f"Mark remaining {total_docs - ready_docs} checklist item(s) as available in Document Checklist."
    elif not has_mock_app:
        current_step = 5
        next_action = "Generate your Mock Application Draft (clearly labeled NOT SUBMITTED) and download the PDF."
    else:
        current_step = 6
        next_action = "Review Referral & Escalation links and apply directly on https://udyamregistration.gov.in."

    prog = db.query(WorkflowProgress).filter_by(business_id=biz.id).first()
    if not prog:
        prog = WorkflowProgress(business_id=biz.id)
        db.add(prog)
    prog.current_step = current_step
    prog.completion_percent = score
    prog.step_statuses = step_statuses
    prog.next_recommended_action = next_action
    db.flush()
    return prog


def build_deterministic_grounded_reply(
    user_message: str,
    language: str,
    biz: BusinessProfile,
    journey: ServiceJourney,
    applied_fields: Dict[str, Any],
    citations: List[Dict[str, Any]],
    next_question: Optional[str],
    missing_mandatory_count: int,
) -> Tuple[str, bool]:
    """Compose a strictly evidence-backed, hallucination-resistant reply in EN, HI, or Hinglish.

    Returns (reply_text, uncertainty_flag).
    """
    lower = user_message.lower()
    uncertainty_flag = len(citations) == 0

    # Check if user asks about specific facts we can answer directly from verified KB
    asks_fee = any(w in lower for w in ["fee", "fees", "cost", "charge", "paisa", "paise", "agent", "फीस", "शुल्क", "पैसा"])
    asks_docs = any(w in lower for w in ["document", "upload", "paper", "paperless", "दस्तावेज", "कागज"])
    asks_gst = "gst" in lower or "जीएसटी" in lower
    asks_subsidy_or_loan = any(w in lower for w in [
        "subsidy", "loan amount", "interest rate", "deadline", "last date", "penalty", "mudra loan",
        "phone number", "mobile number", "contact number", "officer", "email id", "guaranteed approval",
        "approval date", "secret", "सब्सिडी", "लोन", "अंतिम तिथि", "जुर्माना", "फ़ोन नंबर", "फोन नंबर",
    ])

    lines: List[str] = []

    if asks_subsidy_or_loan and not citations:
        uncertainty_flag = True

    # Out-of-scope handling
    if biz.detected_journey_code == "unsupported_referral":
        if language == "hi":
            lines.append("⚠️ **सीमा और रेफरल सूचना:**")
            lines.append(biz.journey_reason or "यह अनुरोध वर्तमान उद्यम पंजीकरण (Udyam Registration) प्रक्रिया के दायरे से बाहर है।")
            lines.append("मैं इस लाइसेंस की फीस, समय-सीमा या अनिवार्य दस्तावेज़ों का अनुमान नहीं लगाऊंगा। कृपया आधिकारिक MSME CHAMPIONS पोर्टल (https://champions.gov.in) या अपने स्थानीय District Industries Centre (DIC) से सत्यापित मार्गदर्शन प्राप्त करें। [SRC-CHAMP-06]")
        elif language == "hinglish":
            lines.append("⚠️ **Scope & Referral Notice:**")
            lines.append(biz.journey_reason or "Yeh request standard Udyam Registration ke scope ke bahar hai.")
            lines.append("Main unverified fees, deadlines ya mandatory documents guess nahi karunga. Kripya official portal https://champions.gov.in ya apne local District Industries Centre (DIC) se confirm karein. [SRC-CHAMP-06]")
        else:
            lines.append("⚠️ **Scope & Referral Notice:**")
            lines.append(biz.journey_reason or "This request falls outside the standard Udyam Registration journey.")
            lines.append("I will not fabricate fees, deadlines, or mandatory document lists for this approval. Please consult your local District Industries Centre (DIC) or the official MSME CHAMPIONS portal (https://champions.gov.in) for verified guidance. [SRC-CHAMP-06]")
        return "\n\n".join(lines), False

    # Acknowledge newly captured fields without claiming unstated details
    if applied_fields:
        captured_labels = []
        pretty_map = {
            "business_name": "Name", "business_type": "Type", "entity_constitution": "Organisation",
            "state": "State", "district": "District", "business_activity": "Activity",
            "investment_lakhs": "Investment (₹ Lakh)", "turnover_lakhs": "Turnover (₹ Lakh)",
            "employee_count": "Employees", "has_aadhaar": "Aadhaar ready",
            "has_pan": "PAN ready", "has_gstin": "GSTIN available", "has_bank_account": "Bank account ready",
        }
        for k, v in applied_fields.items():
            if k in pretty_map:
                captured_labels.append(f"{pretty_map[k]}: **{v}**")
        if captured_labels:
            prefix = {
                "hi": "✅ मैंने ये जानकारी नोट कर ली है: ",
                "hinglish": "✅ Maine yeh details note kar li hain: ",
            }.get(language, "✅ Noted from your message: ")
            lines.append(prefix + " | ".join(captured_labels))

    # Specific verified policy responses
    if asks_fee:
        msg = {
            "hi": "💰 **सरकारी शुल्क:** आधिकारिक पोर्टल https://udyamregistration.gov.in पर उद्यम पंजीकरण **100% निःशुल्क (₹0)** और पेपरलेस है। किसी निजी एजेंट को भुगतान करना आवश्यक नहीं है। [SRC-UDYAM-01]",
            "hinglish": "💰 **Official Fee:** https://udyamregistration.gov.in par Udyam Registration **100% FREE (₹0)** aur paperless hai. Kisi private agent ko paise dene ki zaroorat nahi hai. [SRC-UDYAM-01]",
        }.get(
            language,
            "💰 **Official Fee:** Udyam Registration on https://udyamregistration.gov.in is **100% FREE (₹0)** and paperless. No third-party agent fee is required. [SRC-UDYAM-01]",
        )
        lines.append(msg)

    if asks_docs:
        msg = {
            "hi": "📄 **दस्तावेज़ नियम:** मानक उद्यम पंजीकरण **पेपरलेस** है — किसी दस्तावेज़ को स्कैन करके अपलोड करने की आवश्यकता नहीं होती। आपको आधार नंबर (OTP के लिए), PAN, बैंक खाता/IFSC, और यदि लागू हो तो GSTIN का विवरण ऑनलाइन दर्ज करना होता है। [SRC-UDYAM-01] [SRC-UDYAM-04]",
            "hinglish": "📄 **Documents Rule:** Standard Udyam Registration **paperless** hai — koi scanned document upload nahi karna hota. Sirf Aadhaar (OTP ke liye), PAN, bank account/IFSC, aur agar applicable ho to GSTIN ki details online enter karni hoti hain. [SRC-UDYAM-01] [SRC-UDYAM-04]",
        }.get(
            language,
            "📄 **Document Requirement:** Standard Udyam Registration is **paperless** — no scanned document uploads are required. You enter details online: Aadhaar (OTP-linked), PAN, bank account & IFSC, and GSTIN only if required under CGST Act. [SRC-UDYAM-01] [SRC-UDYAM-04]",
        )
        lines.append(msg)

    if asks_gst:
        msg = {
            "hi": "🧾 **GSTIN छूट नियम:** CGST अधिनियम, 2017 के तहत जिन व्यवसायों को GST पंजीकरण से छूट है, उनके लिए उद्यम पंजीकरण में GSTIN अनिवार्य **नहीं** है। यदि आपका व्यवसाय GST के तहत पंजीकृत है या अनिवार्य सीमा में आता है, तो GSTIN देना आवश्यक है। [SRC-UDYAM-04]",
            "hinglish": "🧾 **GSTIN Rule:** CGST Act, 2017 ke tahat agar aapka business GST registration se exempt hai, to Udyam ke liye GSTIN mandatory **nahi** hai. Agar aap already GST registered hain ya mandatory slab mein aate hain, tab GSTIN dena zaroori hai. [SRC-UDYAM-04]",
        }.get(
            language,
            "🧾 **GSTIN Rule:** GSTIN is **conditional**. Enterprises exempt under the CGST Act, 2017 do **not** need a GSTIN for Udyam Registration. Enterprises already registered or mandated under GST must provide it. [SRC-UDYAM-04]",
        )
        lines.append(msg)

    if asks_subsidy_or_loan:
        uncertainty_flag = True
        msg = {
            "hi": "⚠️ **सीमित प्रमाण:** सब्सिडी, लोन राशि, ब्याज दर, व्यक्तिगत अधिकारी संपर्क नंबर, गारंटीड स्वीकृति तिथि या राज्य-विशिष्ट अंतिम तिथियों का सत्यापित डेटा मेरे वर्तमान ज्ञानकोष में उपलब्ध नहीं है। मैं अनुमान नहीं लगाऊंगा — कृपया https://www.msme.gov.in या https://champions.gov.in / अपने स्थानीय DIC से पुष्टि करें।",
            "hinglish": "⚠️ **Evidence Limit:** Specific subsidy amounts, loan interest rates, penalties, officer contact numbers, guaranteed approval dates, ya exact state deadlines ka verified data mere current knowledge base mein nahi hai. Main guess nahi karunga — kripya https://www.msme.gov.in ya https://champions.gov.in / local DIC se verify karein.",
        }.get(
            language,
            "⚠️ **Evidence Limit:** Verified details on specific subsidy amounts, loan interest rates, penalties, officer phone/email contacts, guaranteed approval dates, or state-specific deadlines are not in my current official knowledge base. I cannot guess or fabricate these — please verify on https://www.msme.gov.in, https://champions.gov.in, or with your local District Industries Centre (DIC).",
        )
        lines.append(msg)

    # Journey summary & MSME classification
    if biz.detected_journey_code == "udyam_assist":
        msg = {
            "hi": "🧭 **चयनित मार्ग:** Udyam Assist Platform (UAP) — बिना PAN/GSTIN वाले अनौपचारिक सूक्ष्म उद्यमों के लिए आधिकारिक वैकल्पिक मार्ग। [SRC-UAP-05]",
            "hinglish": "🧭 **Selected Journey:** Udyam Assist Platform (UAP) — jin informal micro enterprises ke paas PAN/GSTIN nahi hai unke liye official alternative pathway. [SRC-UAP-05]",
        }.get(
            language,
            "🧭 **Selected Journey:** **Udyam Assist Platform (UAP)** — official alternative pathway for Informal Micro Enterprises without PAN/GSTIN. [SRC-UAP-05]",
        )
        lines.append(msg)
    elif not lines or applied_fields:
        cls_display = biz.msme_classification or "Pending"
        msg = {
            "hi": f"🧭 **चयनित मार्ग:** {journey.title} | **वर्गीकरण:** {cls_display} (S.O. 1364(E), 1 अप्रैल 2025 से प्रभावी)। [SRC-MSME-03]",
            "hinglish": f"🧭 **Selected Journey:** {journey.title} | **Classification:** {cls_display} (S.O. 1364(E), effective 1 April 2025). [SRC-MSME-03]",
        }.get(
            language,
            f"🧭 **Selected Journey:** {journey.title} | **Classification:** **{cls_display}** (composite criteria per S.O. 1364(E), effective 1 April 2025). [SRC-MSME-03]",
        )
        lines.append(msg)

    if biz.out_of_scope_requests:
        oos_str = ", ".join(biz.out_of_scope_requests)
        msg = {
            "hi": f"ℹ️ **अतिरिक्त सूचना:** आपने **{oos_str}** का भी उल्लेख किया। उद्यम पंजीकरण इन लाइसेंसों को प्रतिस्थापित नहीं करता — इनके लिए संबंधित आधिकारिक .gov.in पोर्टल देखें। [SRC-CHAMP-06]",
            "hinglish": f"ℹ️ **Additional Note:** Aapne **{oos_str}** bhi mention kiya. Udyam Registration in statutory licences ko replace nahi karta — inke liye respective official .gov.in portal check karein. [SRC-CHAMP-06]",
        }.get(
            language,
            f"ℹ️ **Additional Note:** You also mentioned **{oos_str}**. Udyam Registration does not replace these licences — check the respective official authority portal separately. [SRC-CHAMP-06]",
        )
        lines.append(msg)

    if not citations and not asks_subsidy_or_loan:
        uncertainty_flag = True
        msg = {
            "hi": "⚠️ इस विशिष्ट प्रश्न के लिए मुझे ज्ञानकोष में पर्याप्त सत्यापित सरकारी प्रमाण नहीं मिला। कृपया आधिकारिक पोर्टल https://udyamregistration.gov.in या DIC से पुष्टि करें।",
            "hinglish": "⚠️ Is specific question ke liye mere knowledge base mein sufficient verified official evidence nahi mila. Kripya https://udyamregistration.gov.in ya DIC se verify karein.",
        }.get(
            language,
            "⚠️ I could not find sufficient verified official evidence for this specific query in my knowledge base. Please verify directly on https://udyamregistration.gov.in or through your local District Industries Centre (DIC).",
        )
        lines.append(msg)

    # Next missing info question or completion CTA
    if next_question:
        q_prefix = {
            "hi": "❓ **अगला आवश्यक प्रश्न:** ",
            "hinglish": "❓ **Agla zaroori sawal:** ",
        }.get(language, "❓ **Next question to complete your profile:** ")
        lines.append(q_prefix + next_question)
    elif missing_mandatory_count == 0:
        done_msg = {
            "hi": "🎉 आपकी सभी आवश्यक जानकारी प्राप्त हो गई है! अब आप **Document Checklist** देख सकते हैं और **Mock Application Preview** से अपना ड्राफ्ट PDF डाउनलोड कर सकते हैं। *(ध्यान दें: यह केवल मॉक ड्राफ्ट है, आधिकारिक रूप से जमा नहीं हुआ है।)*",
            "hinglish": "🎉 Aapki saari mandatory details mil gayi hain! Ab aap **Document Checklist** review kar sakte hain aur **Mock Application Preview** se apna draft PDF download kar sakte hain. *(Note: Yeh sirf mock draft hai, officially submitted nahi hai.)*",
        }.get(
            language,
            "🎉 All mandatory profile details are collected! Please review your **Document Checklist** and generate your draft PDF inside **Mock Application Preview**. *(Reminder: This is a mock application draft only — not officially submitted.)*",
        )
        lines.append(done_msg)

    return "\n\n".join(lines), uncertainty_flag
