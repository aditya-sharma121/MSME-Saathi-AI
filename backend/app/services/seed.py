"""Seed official government knowledge base, service journeys, requirements, and demo user."""
from __future__ import annotations

import json
from pathlib import Path

from sqlalchemy.orm import Session

from ..config import get_settings
from ..models import (
    BusinessProfile,
    DocumentChecklistItem,
    JourneyRequirement,
    ServiceJourney,
    SourceDocument,
    User,
    WorkflowProgress,
)


def seed_database(db: Session) -> None:
    settings = get_settings()
    _seed_sources(db, settings.knowledge_base_path)
    _seed_journeys(db)
    _seed_demo_user(db)
    db.commit()


def _seed_sources(db: Session, kb_path: Path) -> None:
    if not kb_path.exists():
        return
    with kb_path.open("r", encoding="utf-8") as fh:
        sources = json.load(fh)

    for src in sources:
        existing = db.query(SourceDocument).filter_by(source_code=src["source_code"]).first()
        if existing:
            existing.title = src["title"]
            existing.authority = src["authority"]
            existing.official_url = src["official_url"]
            existing.document_type = src["document_type"]
            existing.published_date = src.get("published_date")
            existing.verification_status = src.get("verification_status", "verified_official")
            existing.summary = src["summary"]
            existing.tags = src.get("tags", [])
            existing.chunks = src.get("chunks", [])
        else:
            db.add(
                SourceDocument(
                    source_code=src["source_code"],
                    title=src["title"],
                    authority=src["authority"],
                    official_url=src["official_url"],
                    document_type=src["document_type"],
                    published_date=src.get("published_date"),
                    verification_status=src.get("verification_status", "verified_official"),
                    summary=src["summary"],
                    tags=src.get("tags", []),
                    chunks=src.get("chunks", []),
                )
            )
    db.flush()


def _seed_journeys(db: Session) -> None:
    journeys_data = [
        {
            "code": "udyam_registration",
            "title": "Udyam Registration (MSME) [PROVISIONAL]",
            "description": (
                "Online, free, paperless MSME registration under the Ministry of MSME, Government of India. "
                "Marked PROVISIONAL until confirmed by organiser-provided EY Techathon documents."
            ),
            "authority": "Ministry of Micro, Small and Medium Enterprises (MoMSME), Government of India",
            "official_portal_url": "https://udyamregistration.gov.in",
            "status": "provisional",
            "is_supported": True,
            "fee_info": "FREE (Rs 0) — Official portal charges no registration fee.",
            "applicable_conditions": [
                "Manufacturing or service enterprise operating in India.",
                "Composite classification (w.e.f. 1 April 2025, S.O. 1364(E)): Micro (Inv ≤ ₹2.5 Cr, TO ≤ ₹10 Cr), Small (Inv ≤ ₹25 Cr, TO ≤ ₹100 Cr), Medium (Inv ≤ ₹125 Cr, TO ≤ ₹500 Cr).",
                "Valid Aadhaar (proprietor / managing partner / Karta / authorized signatory) for OTP verification.",
                "Valid PAN mandatory for validation against Income Tax database.",
                "GSTIN required ONLY if mandated to register under CGST Act, 2017 (or if already registered).",
                "Only one Udyam Registration per enterprise (multiple activities can be added under one registration).",
            ],
            "next_steps": [
                "Verify your collected business details and classification in the Mock Application Preview.",
                "Keep Aadhaar-linked mobile number active for OTP verification.",
                "Visit the official portal https://udyamregistration.gov.in directly (avoid paid third-party agents).",
                "Select 'For New Entrepreneurs who are not Registered yet as MSME' and complete Aadhaar OTP + PAN validation.",
                "Enter enterprise address, bank account/IFSC, NIC code, employees, investment & turnover, and submit final OTP.",
                "Download your permanent Udyam Registration Number (URN) and QR-coded e-certificate.",
            ],
            "escalation_guidance": (
                "If you encounter Aadhaar/PAN/GSTIN database mismatch or portal errors, contact your local "
                "District Industries Centre (DIC) or raise a grievance on https://champions.gov.in."
            ),
            "source_code": "SRC-UDYAM-01",
            "requirements": [
                (
                    "business_type", "Business Type (Manufacturing / Services)", "information", True, None,
                    "Determines whether the enterprise falls under MSME manufacturing or services activity and NIC selection.",
                    "What type of business is this — manufacturing, services, or trading?",
                    "यह किस प्रकार का व्यवसाय है — मैन्युफैक्चरिंग (उत्पादन), सेवा (सर्विसेज़) या ट्रेडिंग?",
                    "Yeh kis type ka business hai — manufacturing, services, ya trading?",
                    "SRC-UDYAM-01", 1,
                ),
                (
                    "state", "State / Union Territory", "information", True, None,
                    "Required for official enterprise/unit address and identifying the relevant state District Industries Centre (DIC).",
                    "Which state and district is your business located in?",
                    "आपका व्यवसाय किस राज्य और जिले में स्थित है?",
                    "Aapka business kis state aur district mein located hai?",
                    "SRC-UDYAM-01", 2,
                ),
                (
                    "district", "District", "information", True, None,
                    "Required for unit address on the Udyam form and local DIC handholding referral.",
                    "Which district is your business located in?",
                    "आपका व्यवसाय किस जिले में स्थित है?",
                    "Aapka business kis district mein hai?",
                    "SRC-UDYAM-01", 3,
                ),
                (
                    "business_activity", "Main Business Activity (for NIC Code)", "information", True, None,
                    "Used to select the appropriate National Industrial Classification (NIC) code on the Udyam portal.",
                    "What main product do you manufacture or what service do you provide?",
                    "आप मुख्य रूप से कौन-सा उत्पाद बनाते हैं या क्या सेवा देते हैं?",
                    "Aap mainly kaunsa product banate hain ya kya service dete hain?",
                    "SRC-UDYAM-01", 4,
                ),
                (
                    "entity_constitution", "Organisation / Entity Type", "information", True, None,
                    "Determines whose Aadhaar is required for OTP verification (proprietor, managing partner, Karta, or authorized signatory).",
                    "What is the organisation type of your business (e.g., Proprietorship, Partnership, LLP, Private Limited, HUF)?",
                    "आपके व्यवसाय का प्रकार (संरचना) क्या है — प्रोप्राइटरशिप, पार्टनरशिप, LLP, प्राइवेट लिमिटेड या HUF?",
                    "Aapke business ka structure kya hai — Proprietorship, Partnership, LLP, Pvt Ltd, ya HUF?",
                    "SRC-UDYAM-04", 5,
                ),
                (
                    "investment_lakhs", "Investment in Plant & Machinery / Equipment", "information", True, None,
                    "Used under composite criteria (S.O. 1364(E)) to classify Micro (≤ ₹2.5 Cr), Small (≤ ₹25 Cr), or Medium (≤ ₹125 Cr). Excludes land & building.",
                    "What is your approximate investment in plant, machinery, or equipment (in ₹ Lakh or Crore, excluding land & building)?",
                    "प्लांट, मशीनरी या उपकरणों में आपका अनुमानित निवेश कितना है (₹ लाख या करोड़ में, ज़मीन और भवन को छोड़कर)?",
                    "Plant, machinery ya equipment mein approx kitna investment hai (₹ Lakh ya Crore mein, land & building chhodkar)?",
                    "SRC-MSME-03", 6,
                ),
                (
                    "turnover_lakhs", "Annual Turnover (excluding exports)", "information", True, None,
                    "Used with investment under composite criteria (S.O. 1364(E)) to classify Micro (≤ ₹10 Cr), Small (≤ ₹100 Cr), or Medium (≤ ₹500 Cr).",
                    "What is your expected or last annual turnover (in ₹ Lakh or Crore, excluding exports)?",
                    "आपका अनुमानित या पिछला वार्षिक टर्नओवर कितना है (₹ लाख या करोड़ में, निर्यात को छोड़कर)?",
                    "Aapka expected ya pichla annual turnover kitna hai (₹ Lakh ya Crore mein, exports chhodkar)?",
                    "SRC-MSME-03", 7,
                ),
                (
                    "has_aadhaar", "Aadhaar Card Readiness (OTP-linked mobile)", "document", True, None,
                    "Mandatory for online OTP-based identity authentication on udyamregistration.gov.in.",
                    "Does the proprietor / managing partner / authorized signatory have an Aadhaar number linked to an active mobile number for OTP?",
                    "क्या मालिक / मैनेजिंग पार्टनर / अधिकृत व्यक्ति के पास OTP के लिए मोबाइल नंबर से लिंक आधार कार्ड है?",
                    "Kya owner / managing partner / authorized signatory ke paas OTP-linked Aadhaar card hai?",
                    "SRC-UDYAM-04", 8,
                ),
                (
                    "has_pan", "PAN Card Readiness", "document", True, None,
                    "Mandatory on the standard Udyam portal to validate entity details against Income Tax and GST databases.",
                    "Do you have a valid PAN card for the proprietor or business entity?",
                    "क्या आपके या आपके व्यवसाय के पास वैध PAN कार्ड है?",
                    "Kya aapke paas ya business ke paas valid PAN card hai?",
                    "SRC-UDYAM-04", 9,
                ),
                (
                    "has_gstin", "GSTIN Status (Conditional)", "condition", False,
                    "Mandatory ONLY if your enterprise is required to register under the CGST Act, 2017 or already has a GSTIN.",
                    "Portal auto-links GST turnover where applicable; exempt enterprises do not need GSTIN.",
                    "Do you already have a GSTIN number, or are you exempt from GST registration?",
                    "क्या आपके पास GSTIN नंबर है, या आप GST पंजीकरण से छूट प्राप्त (exempt) हैं?",
                    "Kya aapke paas GSTIN hai, ya aap GST se exempt hain?",
                    "SRC-UDYAM-04", 10,
                ),
                (
                    "business_name", "Enterprise / Business Name", "information", True, None,
                    "Printed on the Udyam Registration e-certificate and used in the mock application draft.",
                    "What is the official name of your business (or proposed name if starting new)?",
                    "आपके व्यवसाय का नाम क्या है (या नया शुरू करने पर प्रस्तावित नाम)?",
                    "Aapke business ka naam kya hai (ya proposed name)?",
                    "SRC-UDYAM-01", 11,
                ),
                (
                    "employee_count", "Number of Employees", "information", True, None,
                    "Requested on the official Udyam Registration form for workforce declaration.",
                    "Approximately how many people work (or will work) in your business?",
                    "आपके व्यवसाय में लगभग कितने कर्मचारी काम करते हैं (या करेंगे)?",
                    "Aapke business mein approx kitne employees kaam karte hain (ya karenge)?",
                    "SRC-UDYAM-01", 12,
                ),
                (
                    "has_bank_account", "Bank Account & IFSC Readiness", "document", True, None,
                    "Bank account number and IFSC code are entered on the official Udyam Registration form.",
                    "Do you have a bank account number and IFSC code ready for the business?",
                    "क्या आपके पास व्यवसाय के लिए बैंक खाता संख्या और IFSC कोड तैयार है?",
                    "Kya aapke paas business ke liye bank account number aur IFSC code ready hai?",
                    "SRC-UDYAM-01", 13,
                ),
            ],
        },
        {
            "code": "udyam_assist",
            "title": "Udyam Assist Platform (UAP) — Informal Micro Enterprises",
            "description": (
                "Official alternative pathway for Informal Micro Enterprises (IMEs) that do not possess PAN, GSTIN, "
                "or formal Income Tax filings required by the main Udyam portal."
            ),
            "authority": "Ministry of MSME & SIDBI, Government of India",
            "official_portal_url": "https://udyamregistration.gov.in",
            "status": "verified",
            "is_supported": True,
            "fee_info": "No fee charged for official UAP onboarding (confirm via official portal / DIC).",
            "applicable_conditions": [
                "Enterprise is an Informal Micro Enterprise (IME).",
                "Does not possess PAN or GSTIN required for standard Udyam Registration.",
                "Micro threshold: Investment ≤ ₹2.5 Cr and Annual Turnover ≤ ₹10 Cr (S.O. 1364(E)).",
            ],
            "next_steps": [
                "Consult your local District Industries Centre (DIC) or authorized facilitating agency for UAP onboarding.",
                "Verify eligibility details through the official portal https://udyamregistration.gov.in.",
                "If eligible to obtain a PAN card later, you can migrate to standard Udyam Registration.",
            ],
            "escalation_guidance": (
                "Route to District Industries Centre (DIC) or MSME CHAMPIONS portal (https://champions.gov.in) "
                "for verified onboarding guidance without PAN."
            ),
            "source_code": "SRC-UAP-05",
            "requirements": [
                (
                    "business_activity", "Main Business Activity", "information", True, None,
                    "Identifies informal micro-enterprise sector.",
                    "What product do you sell/make or what service do you offer?",
                    "आप क्या उत्पाद बेचते/बनाते हैं या क्या सेवा देते हैं?",
                    "Aap kya product banate/bechte hain ya kya service dete hain?",
                    "SRC-UAP-05", 1,
                ),
                (
                    "state", "State / District", "information", True, None,
                    "Needed to refer to the appropriate state DIC.",
                    "Which state and district is your business in?",
                    "आपका व्यवसाय किस राज्य और जिले में है?",
                    "Aapka business kis state aur district mein hai?",
                    "SRC-UAP-05", 2,
                ),
                (
                    "has_aadhaar", "Aadhaar Readiness", "document", True, None,
                    "Primary identity reference for promoter.",
                    "Do you have an Aadhaar card?",
                    "क्या आपके पास आधार कार्ड है?",
                    "Kya aapke paas Aadhaar card hai?",
                    "SRC-UAP-05", 3,
                ),
            ],
        },
        {
            "code": "unsupported_referral",
            "title": "Referral & Escalation (Outside Udyam Scope)",
            "description": (
                "Used when the user requests statutory/sector-specific licences outside Udyam Registration "
                "(e.g., FSSAI, Pollution NOC, MCA Company Incorporation, GST Registration, Trademark, IEC) "
                "or when the enterprise exceeds MSME limits."
            ),
            "authority": "Respective Central / State Statutory Authority & DIC",
            "official_portal_url": "https://champions.gov.in",
            "status": "referral_only",
            "is_supported": False,
            "fee_info": "Varies by statutory authority — NOT fabricated here. Check the respective official .gov.in portal.",
            "applicable_conditions": [
                "Requested approval is outside the single Udyam Registration journey covered by this assistant.",
                "Or enterprise exceeds revised MSME thresholds (Investment > ₹125 Cr or Turnover > ₹500 Cr).",
            ],
            "next_steps": [
                "Review whether Udyam Registration still applies separately to your business.",
                "Visit the official MSME CHAMPIONS portal (https://champions.gov.in) or contact your local DIC for referral to the exact statutory department.",
                "Confirm fees, documents, and deadlines directly on the official authority portal before submitting any application.",
            ],
            "escalation_guidance": (
                "This requirement is outside verified Udyam Registration evidence. Do not rely on guessed fees or documents; "
                "escalate to the respective official department or DIC."
            ),
            "source_code": "SRC-CHAMP-06",
            "requirements": [],
        },
    ]

    for jdata in journeys_data:
        reqs = jdata.pop("requirements")
        existing = db.query(ServiceJourney).filter_by(code=jdata["code"]).first()
        if existing:
            for k, v in jdata.items():
                setattr(existing, k, v)
            journey = existing
        else:
            journey = ServiceJourney(**jdata)
            db.add(journey)
            db.flush()

        for (
            field_key, label, category, is_mandatory, condition_note, why_needed,
            q_en, q_hi, q_hinglish, source_code, sort_order,
        ) in reqs:
            ex_req = (
                db.query(JourneyRequirement)
                .filter_by(journey_id=journey.id, field_key=field_key)
                .first()
            )
            if ex_req:
                ex_req.label = label
                ex_req.category = category
                ex_req.is_mandatory = is_mandatory
                ex_req.condition_note = condition_note
                ex_req.why_needed = why_needed
                ex_req.question_en = q_en
                ex_req.question_hi = q_hi
                ex_req.question_hinglish = q_hinglish
                ex_req.source_code = source_code
                ex_req.sort_order = sort_order
            else:
                db.add(
                    JourneyRequirement(
                        journey_id=journey.id,
                        field_key=field_key,
                        label=label,
                        category=category,
                        is_mandatory=is_mandatory,
                        condition_note=condition_note,
                        why_needed=why_needed,
                        question_en=q_en,
                        question_hi=q_hi,
                        question_hinglish=q_hinglish,
                        source_code=source_code,
                        sort_order=sort_order,
                    )
                )
    db.flush()


def _seed_demo_user(db: Session) -> None:
    demo = db.query(User).filter_by(email="demo.owner@msmesaathi.local").first()
    if demo:
        return
    demo = User(
        name="Rajesh Kumar (Demo)",
        email="demo.owner@msmesaathi.local",
        preferred_language="en",
        is_demo=True,
    )
    db.add(demo)
    db.flush()

    # Sample fictional business pre-seeded cleanly as partially filled so judges see workflow immediately
    biz = BusinessProfile(
        user_id=demo.id,
        owner_name="Rajesh Kumar",
        business_name="Taj Step Footwear",
        business_type="manufacturing",
        entity_constitution="proprietorship",
        state="Uttar Pradesh",
        district="Agra",
        business_activity="Small leather footwear manufacturing unit",
        nic_category_hint="Manufacture of footwear (NIC Division 15 — verify exact 5-digit code on portal)",
        investment_lakhs=45.0,
        turnover_lakhs=180.0,
        employee_count=12,
        msme_classification="Micro",
        has_aadhaar=True,
        has_pan=True,
        has_gstin=False,
        is_gst_mandatory=False,
        has_bank_account=True,
        registration_requirement="Udyam Registration for small manufacturing business in Agra",
        detected_journey_code="udyam_registration",
        journey_confidence=0.92,
        journey_reason=(
            "Manufacturing enterprise in India with Aadhaar and PAN ready, investment ₹45.0 Lakh (≤ ₹250 Lakh) "
            "and turnover ₹180.0 Lakh (≤ ₹1000 Lakh) qualifies as a Micro Enterprise under revised S.O. 1364(E) limits."
        ),
        available_fields=[
            "business_type", "state", "district", "business_activity", "entity_constitution",
            "investment_lakhs", "turnover_lakhs", "has_aadhaar", "has_pan", "has_gstin",
            "business_name", "employee_count", "has_bank_account",
        ],
        missing_fields=[],
        unresolved_questions=[],
        out_of_scope_requests=[],
        escalation_needed=False,
    )
    db.add(biz)
    db.flush()

    # Pre-seed checklist items using verified official references
    from .checklist_service import sync_checklist_for_business
    from .journey_engine import update_workflow_progress

    sync_checklist_for_business(db, biz)
    update_workflow_progress(db, biz)
    db.flush()
