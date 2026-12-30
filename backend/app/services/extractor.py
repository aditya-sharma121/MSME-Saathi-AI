"""Structured entity extractor for English, Hindi, and Hinglish business inputs.

STRICT RULE: Never invent values that the user did not state or clearly imply.
Supports partial incremental extraction across multi-turn conversations.
"""
from __future__ import annotations

import re
from typing import Any, Dict, List, Optional, Tuple

# Known Indian district -> state mapping for reliable location detection without hallucination
DISTRICT_TO_STATE: Dict[str, str] = {
    "agra": "Uttar Pradesh",
    "आगरा": "Uttar Pradesh",
    "kanpur": "Uttar Pradesh",
    "कानपुर": "Uttar Pradesh",
    "lucknow": "Uttar Pradesh",
    "लखनऊ": "Uttar Pradesh",
    "varanasi": "Uttar Pradesh",
    "वाराणसी": "Uttar Pradesh",
    "noida": "Uttar Pradesh",
    "नोएडा": "Uttar Pradesh",
    "ghaziabad": "Uttar Pradesh",
    "meerut": "Uttar Pradesh",
    "jaipur": "Rajasthan",
    "जयपुर": "Rajasthan",
    "jodhpur": "Rajasthan",
    "udaipur": "Rajasthan",
    "kota": "Rajasthan",
    "mumbai": "Maharashtra",
    "मुंबई": "Maharashtra",
    "pune": "Maharashtra",
    "पुणे": "Maharashtra",
    "nagpur": "Maharashtra",
    "nashik": "Maharashtra",
    "surat": "Gujarat",
    "सूरत": "Gujarat",
    "ahmedabad": "Gujarat",
    "अहमदाबाद": "Gujarat",
    "vadodara": "Gujarat",
    "rajkot": "Gujarat",
    "bengaluru": "Karnataka",
    "bangalore": "Karnataka",
    "बेंगलुरु": "Karnataka",
    "mysuru": "Karnataka",
    "mysore": "Karnataka",
    "hyderabad": "Telangana",
    "हैदराबाद": "Telangana",
    "chennai": "Tamil Nadu",
    "चेन्नई": "Tamil Nadu",
    "coimbatore": "Tamil Nadu",
    "madurai": "Tamil Nadu",
    "kolkata": "West Bengal",
    "कोलकाता": "West Bengal",
    "delhi": "Delhi",
    "new delhi": "Delhi",
    "दिल्ली": "Delhi",
    "gurugram": "Haryana",
    "gurgaon": "Haryana",
    "faridabad": "Haryana",
    "ludhiana": "Punjab",
    "amritsar": "Punjab",
    "patna": "Bihar",
    "पटना": "Bihar",
    "bhopal": "Madhya Pradesh",
    "indore": "Madhya Pradesh",
    "इंदौर": "Madhya Pradesh",
    "kochi": "Kerala",
    "thiruvananthapuram": "Kerala",
    "bhubaneswar": "Odisha",
    "guwahati": "Assam",
    "chandigarh": "Chandigarh",
    "dehradun": "Uttarakhand",
    "ranchi": "Jharkhand",
    "raipur": "Chhattisgarh",
}

STATES: List[str] = [
    "Uttar Pradesh", "Maharashtra", "Karnataka", "Tamil Nadu", "Gujarat",
    "Rajasthan", "West Bengal", "Telangana", "Andhra Pradesh", "Kerala",
    "Madhya Pradesh", "Bihar", "Punjab", "Haryana", "Odisha", "Assam",
    "Jharkhand", "Chhattisgarh", "Uttarakhand", "Himachal Pradesh", "Goa",
    "Delhi", "Chandigarh", "Jammu and Kashmir", "Puducherry", "Tripura",
]

STATE_ALIASES: Dict[str, str] = {
    "up": "Uttar Pradesh",
    "u.p.": "Uttar Pradesh",
    "उत्तर प्रदेश": "Uttar Pradesh",
    "mp": "Madhya Pradesh",
    "मप्र": "Madhya Pradesh",
    "मध्य प्रदेश": "Madhya Pradesh",
    "महाराष्ट्र": "Maharashtra",
    "राजस्थान": "Rajasthan",
    "गुजरात": "Gujarat",
    "कर्नाटक": "Karnataka",
    "तमिलनाडु": "Tamil Nadu",
    "बिहार": "Bihar",
    "पंजाब": "Punjab",
    "हरियाणा": "Haryana",
}

OUT_OF_SCOPE_KEYWORDS: Dict[str, str] = {
    "fssai": "FSSAI Food Licence (Food Safety and Standards Authority of India)",
    "food license": "FSSAI Food Licence",
    "food licence": "FSSAI Food Licence",
    "फूड लाइसेंस": "FSSAI Food Licence",
    "pollution": "State Pollution Control Board (SPCB) NOC / Consent",
    "noc": "Pollution / Local Authority NOC",
    "प्रदूषण": "State Pollution Control Board NOC",
    "trademark": "Trademark Registration (IP India)",
    "patent": "Patent Registration (IP India)",
    "iec": "Import-Export Code (DGFT)",
    "import export": "Import-Export Code (DGFT)",
    "export license": "Import-Export Code (DGFT)",
    "drug license": "Drug Licence (State Drugs Control)",
    "drug licence": "Drug Licence (State Drugs Control)",
    "pharmacy license": "Drug / Pharmacy Licence",
    "mca": "Company / LLP Incorporation (Ministry of Corporate Affairs)",
    "incorporate a company": "Company Incorporation (MCA)",
    "register a private limited": "Company Incorporation (MCA)",
    "shop act": "Shop and Establishment Registration (State Labour Dept)",
    "shop and establishment": "Shop and Establishment Registration (State Labour Dept)",
    "gumasta": "Shop and Establishment Registration (State Labour Dept)",
    "trade license": "Municipal Trade Licence",
    "trade licence": "Municipal Trade Licence",
    "factory license": "Factory Licence (State Factories Dept)",
    "factory licence": "Factory Licence (State Factories Dept)",
    "fire noc": "Fire Safety NOC (State Fire Services)",
    "gst registration": "GST Registration (GST Portal — gst.gov.in)",
    "apply for gst": "GST Registration (GST Portal — gst.gov.in)",
    "new gst": "GST Registration (GST Portal — gst.gov.in)",
    "liquor": "State Excise / Liquor Licence",
    "passport": "Passport Services (MEA)",
}

ACTIVITY_HINTS: List[Tuple[List[str], str, str]] = [
    (["footwear", "shoe", "leather", "जूता", "चप्पल", "चमड़े"], "Footwear / leather goods manufacturing", "NIC Division 15 (verify exact 5-digit code on portal)"),
    (["textile", "garment", "cloth", "kapda", "kapde", "saree", "apparel", "कपड़ा", "वस्त्र", "सिलाई"], "Textile / garment activity", "NIC Division 13/14 (verify exact 5-digit code on portal)"),
    (["food", "bakery", "spice", "masala", "pickle", "achar", "papad", "sweet", "restaurant", "cafe", "मशाल", "मसाला", "बेकरी", "मिठाई", "अचार"], "Food products / processing", "NIC Division 10/56 (verify exact 5-digit code on portal)"),
    (["kirana", "grocery", "general store", "किराना", "राशन"], "Retail grocery / kirana store", "NIC Division 47 (verify retail eligibility rules on portal)"),
    (["software", "it service", "web", "app development", "consulting", "digital marketing", "saas", "सॉफ्टवेयर", "आईटी"], "IT / software / digital services", "NIC Division 62/63 (verify exact 5-digit code on portal)"),
    (["furniture", "wood", "carpentry", "फर्नीचर", "लकड़ी"], "Wood / furniture manufacturing", "NIC Division 31 (verify exact 5-digit code on portal)"),
    (["auto", "spare part", "metal", "welding", "machine", "hardware", "स्टील", "मशीन", "ऑटो"], "Metal / machinery / auto component manufacturing", "NIC Division 25/28/29 (verify exact 5-digit code on portal)"),
    (["plastic", "packaging", "box", "carton", "पैकेजिंग", "प्लास्टिक"], "Packaging / plastic products", "NIC Division 17/22 (verify exact 5-digit code on portal)"),
    (["handicraft", "pottery", "art", "jewellery", "jewelry", "हस्तशिल्प", "गहने"], "Handicraft / artisan production", "NIC Division 32 (verify exact 5-digit code on portal)"),
    (["salon", "beauty", "parlour", "repair", "tailoring", "electrician", "salon", "ब्यूटी", "मरम्मत"], "Personal / repair services", "NIC Division 95/96 (verify exact 5-digit code on portal)"),
    (["dairy", "milk", "डेयरी", "दूध"], "Dairy products / processing", "NIC Division 105 (verify exact 5-digit code on portal)"),
]


def _parse_amount_to_lakhs(text: str) -> Optional[float]:
    """Converts amount phrases like '45 lakh', '2.5 crore', '500000', '₹1.8 cr', '20 लाख' to INR Lakhs."""
    t = text.lower().replace(",", "")
    # Crore patterns
    m_cr = re.search(r"(\d+(?:\.\d+)?)\s*(?:crore|crores|cr\.?|करोड़|करोड)", t)
    if m_cr:
        return round(float(m_cr.group(1)) * 100.0, 2)
    # Lakh patterns
    m_lk = re.search(r"(\d+(?:\.\d+)?)\s*(?:lakh|lakhs|lac|lacs|लाख)", t)
    if m_lk:
        return round(float(m_lk.group(1)), 2)
    # Thousand patterns
    m_th = re.search(r"(\d+(?:\.\d+)?)\s*(?:thousand|k\b|हज़ार|हजार)", t)
    if m_th:
        return round(float(m_th.group(1)) / 100.0, 3)
    # Plain rupee number >= 10000
    m_num = re.search(r"(?:rs\.?|inr|₹)?\s*(\d{5,11})\b", t)
    if m_num:
        return round(float(m_num.group(1)) / 100_000.0, 2)
    return None


def _detect_yes_no(lower: str, positive_terms: List[str], negative_terms: List[str]) -> Optional[bool]:
    def _matches(term: str) -> bool:
        if term.isascii() and len(term) <= 4:
            return re.search(rf"\b{re.escape(term)}\b", lower) is not None
        return term in lower

    for neg in negative_terms:
        if _matches(neg):
            return False
    for pos in positive_terms:
        if _matches(pos):
            return True
    return None


def _is_question_message(raw: str, lower: str) -> bool:
    if raw.strip().endswith("?"):
        return True
    q_words = ["kitna", "kaise", "kahan", "kab", "kyun", "what", "how", "when", "where", "which", "कितना", "कितनी", "कैसे", "कहां", "कब", "क्यों"]
    return any(re.search(rf"\b{re.escape(w)}\b", lower) if w.isascii() else (w in lower) for w in q_words)


def detect_language(text: str, preferred: str = "en") -> str:
    """Detect Devanagari Hindi, Hinglish markers, or English."""
    if re.search(r"[\u0900-\u097F]", text):
        return "hi"
    hinglish_markers = [
        "mera", "mere", "meri", "hai", "hain", "nahi", "chahiye", "kaise", "kya",
        "mein", "karna", "shuru", "vyapar", "dukaan", "dukan", "batao", "bataiye",
        "madad", "paise", "paisa", "kitna", "hoga", "milega", "aap", "mujhe",
        "humara", "hamara", "kahan", "kab", "kyun", "karta", "karti",
    ]
    words = set(re.findall(r"[a-z]+", text.lower()))
    if len(words & set(hinglish_markers)) >= 2:
        return "hinglish"
    return preferred or "en"


def extract_business_fields(
    message: str,
    last_asked_field: Optional[str] = None,
) -> Dict[str, Any]:
    """Extract only explicitly stated or clearly implied structured fields."""
    raw = message.strip()
    lower = raw.lower()
    extracted: Dict[str, Any] = {}

    # 1. Business Type
    if any(w in lower for w in ["manufactur", "factory", "unit", "plant", "banata", "banate", "banao", "utpadan", "मैन्युफैक्चर", "उत्पादन", "फैक्ट्री", "कारखाना", "निर्माण", "बनाने"]):
        extracted["business_type"] = "manufacturing"
    elif any(w in lower for w in ["service", "services", "consulting", "agency", "software", "it company", "repair", "salon", "parlour", "seva", "सेवा", "सर्विस", "सॉफ्टवेयर"]):
        extracted["business_type"] = "services"
    elif any(w in lower for w in ["trading", "retail", "wholesale", "shop", "store", "kirana", "bechta", "bechte", "दुकान", "किराना", "ट्रेडिंग", "व्यापार"]):
        extracted["business_type"] = "trading"

    # 2. Entity Constitution
    if any(w in lower for w in ["proprietor", "proprietorship", "sole", "akela", "apna khud", "प्रोप्राइटर", "एकल"]):
        extracted["entity_constitution"] = "proprietorship"
    elif any(w in lower for w in ["partnership", "partner", "पार्टनरशिप", "साझेदारी"]):
        extracted["entity_constitution"] = "partnership"
    elif "llp" in lower or "limited liability partnership" in lower:
        extracted["entity_constitution"] = "llp"
    elif any(w in lower for w in ["private limited", "pvt ltd", "pvt. ltd", "opc", "company", "कंपनी", "प्राइवेट लिमिटेड"]):
        extracted["entity_constitution"] = "pvt_ltd"
    elif "huf" in lower or "hindu undivided" in lower:
        extracted["entity_constitution"] = "huf"
    elif any(w in lower for w in ["cooperative", "co-operative", "society", "trust", "सहकारी", "ट्रस्ट"]):
        extracted["entity_constitution"] = "cooperative"

    # 3. Location (District & State)
    for dist_key, st_name in DISTRICT_TO_STATE.items():
        if re.search(rf"(?<!\w){re.escape(dist_key)}(?!\w)", lower) or dist_key in raw:
            extracted["district"] = dist_key.title() if dist_key.isascii() else _ascii_district_name(dist_key)
            extracted["state"] = st_name
            break

    if "state" not in extracted:
        for st in STATES:
            if st.lower() in lower:
                extracted["state"] = st
                break
        if "state" not in extracted:
            for alias, st_name in STATE_ALIASES.items():
                if re.search(rf"(?<!\w){re.escape(alias)}(?!\w)", lower) or alias in raw:
                    extracted["state"] = st_name
                    break

    # 4. Activity & NIC hint
    for keywords, act_label, nic_hint in ACTIVITY_HINTS:
        if any(k in lower for k in keywords):
            extracted["business_activity"] = act_label
            extracted["nic_category_hint"] = nic_hint
            break

    # 5. Investment & Turnover extraction
    # Look specifically near keywords so we never mix investment with turnover
    inv_match = re.search(
        r"(?:investment|invest|lagat|machinery|plant|equipment|capital|निवेश|लागत|मशीनरी)[^.\n;,]{0,35}?(\d+(?:\.\d+)?\s*(?:crore|crores|cr\.?|lakh|lakhs|lac|lacs|thousand|k|करोड़|करोड|लाख|हज़ार|हजार)|\d{5,11})",
        lower,
    )
    if inv_match:
        val = _parse_amount_to_lakhs(inv_match.group(1))
        if val is not None and val >= 0:
            extracted["investment_lakhs"] = val

    to_match = re.search(
        r"(?:turnover|revenue|sales|annual income|bikri|टर्नओवर|बिक्री|सालाना)[^.\n;,]{0,35}?(\d+(?:\.\d+)?\s*(?:crore|crores|cr\.?|lakh|lakhs|lac|lacs|thousand|k|करोड़|करोड|लाख|हज़ार|हजार)|\d{5,11})",
        lower,
    )
    if to_match:
        val = _parse_amount_to_lakhs(to_match.group(1))
        if val is not None and val >= 0:
            extracted["turnover_lakhs"] = val

    # Handle direct contextual answers when assistant explicitly asked for investment or turnover
    if last_asked_field == "investment_lakhs" and "investment_lakhs" not in extracted:
        val = _parse_amount_to_lakhs(lower)
        if val is not None:
            extracted["investment_lakhs"] = val
    elif last_asked_field == "turnover_lakhs" and "turnover_lakhs" not in extracted:
        val = _parse_amount_to_lakhs(lower)
        if val is not None:
            extracted["turnover_lakhs"] = val

    # 6. Employee count
    emp_match = re.search(
        r"(\d{1,5})\s*(?:employees|employee|staff|workers|worker|people|log|karamchari|कर्मचारी|लोग|मज़दूर|मजदूर)",
        lower,
    )
    if emp_match:
        extracted["employee_count"] = int(emp_match.group(1))
    elif last_asked_field == "employee_count":
        plain_int = re.search(r"\b(\d{1,4})\b", lower)
        if plain_int:
            extracted["employee_count"] = int(plain_int.group(1))

    # 7. Business name
    name_match = re.search(
        r"(?:business name is|name is|called|enterprise name is|firm name is|shop name is|naam hai|naam)\s+['\"]?([A-Za-z0-9 &.,'-]{2,60})['\"]?",
        raw,
        re.IGNORECASE,
    )
    if name_match:
        candidate = name_match.group(1).strip(" .,'\"")
        if candidate.lower() not in {"hai", "kya", "nahi", "yes", "no", "ok"} and len(candidate) >= 2:
            extracted["business_name"] = candidate
    elif last_asked_field == "business_name" and 2 <= len(raw) <= 60 and not raw.endswith("?"):
        extracted["business_name"] = raw.strip(" .,'\"")

    # 8. Aadhaar / PAN / GSTIN / Bank readiness
    is_question = _is_question_message(raw, lower)
    if "aadhaar" in lower or "aadhar" in lower or "आधार" in lower:
        yn = _detect_yes_no(
            lower,
            ["have aadhaar", "have aadhar", "aadhaar hai", "aadhar hai", "yes", "available", "ready", "link", "आधार है", "हाँ", "हां"],
            ["no aadhaar", "no aadhar", "don't have aadhaar", "dont have aadhaar", "without aadhaar", "aadhaar nahi", "aadhar nahi", "नहीं है आधार", "आधार नहीं"],
        )
        if yn is not None:
            extracted["has_aadhaar"] = yn
    elif last_asked_field == "has_aadhaar" and not is_question:
        yn = _detect_yes_no(lower, ["yes", "have", "hai", "ready", "haan", "ha", "हाँ", "हां", "available"], ["no", "nahi", "don't", "dont", "नहीं"])
        if yn is not None:
            extracted["has_aadhaar"] = yn

    if re.search(r"\bpan\b", lower) or "पैन" in raw:
        yn = _detect_yes_no(
            lower,
            ["have pan", "pan card hai", "pan hai", "got pan", "valid pan", "पैन है", "पैन कार्ड है"],
            ["no pan", "don't have pan", "dont have pan", "do not have pan", "without pan", "pan nahi", "bina pan", "pan card nahi", "पैन नहीं", "पैन कार्ड नहीं", "पैन नहीं है"],
        )
        if yn is not None:
            extracted["has_pan"] = yn
    elif last_asked_field == "has_pan" and not is_question:
        yn = _detect_yes_no(lower, ["yes", "have", "hai", "ready", "haan", "ha", "हाँ", "हां"], ["no", "nahi", "don't", "dont", "नहीं"])
        if yn is not None:
            extracted["has_pan"] = yn

    if "gst" in lower or "जीएसटी" in raw:
        if any(p in lower for p in ["exempt", "not required", "chhoot", "छूट", "exempted", "no gst", "gst nahi", "don't have gst", "dont have gst", "do not have gst", "without gst", "जीएसटी नहीं", "जीएसटी नंबर नहीं"]):
            extracted["has_gstin"] = False
            if any(p in lower for p in ["exempt", "not required", "छूट"]):
                extracted["is_gst_mandatory"] = False
        elif any(p in lower for p in ["have gst", "gstin hai", "gst hai", "already registered", "gst registered", "जीएसटी है"]):
            extracted["has_gstin"] = True
    elif last_asked_field == "has_gstin" and not is_question:
        if any(p in lower for p in ["exempt", "not required", "no", "nahi", "don't", "dont", "नहीं", "छूट"]):
            extracted["has_gstin"] = False
            if "exempt" in lower or "छूट" in lower:
                extracted["is_gst_mandatory"] = False
        elif any(p in lower for p in ["yes", "have", "hai", "haan", "हाँ"]):
            extracted["has_gstin"] = True

    if any(w in lower for w in ["bank account", "ifsc", "current account", "बैंक खाता", "बैंक"]):
        yn = _detect_yes_no(
            lower,
            ["have bank", "account hai", "bank account hai", "ready", "haan", "yes", "बैंक खाता है", "तैयार"],
            ["no bank", "don't have bank", "dont have bank", "bank account nahi", "खाता नहीं", "नहीं है"],
        )
        if yn is not None:
            extracted["has_bank_account"] = yn
    elif last_asked_field == "has_bank_account" and not is_question:
        yn = _detect_yes_no(lower, ["yes", "have", "hai", "ready", "haan", "ha", "हाँ", "हां"], ["no", "nahi", "don't", "dont", "नहीं"])
        if yn is not None:
            extracted["has_bank_account"] = yn

    # 9. Out-of-scope / non-Udyam licence requests
    out_of_scope: List[str] = []
    for kw, label in OUT_OF_SCOPE_KEYWORDS.items():
        if kw in lower and label not in out_of_scope:
            out_of_scope.append(label)
    if out_of_scope:
        extracted["out_of_scope_requests"] = out_of_scope

    # 10. Detect grievance / mismatch escalation trigger
    if any(w in lower for w in ["mismatch", "otp not coming", "portal error", "rejected", "error on portal", "stuck", "grievance", "complaint", "शिकायत", "गलती"]):
        extracted["has_portal_issue"] = True

    # 11. Detect registration intent summary if explicitly mentioned
    if any(w in lower for w in ["udyam", "msme", "register", "registration", "उद्यम", "पंजीकरण", "start a", "start my", "shuru"]):
        extracted["registration_requirement"] = raw[:180]

    # 12. Direct short reply fallback for state/district when explicitly asked
    if last_asked_field in ("state", "district") and "district" not in extracted and "state" not in extracted:
        if 2 <= len(raw) <= 60 and not raw.endswith("?"):
            parts = [p.strip() for p in re.split(r"[,/]", raw) if p.strip()]
            if len(parts) >= 2:
                extracted["district"] = parts[0].title()
                extracted["state"] = parts[1].title()
            elif len(parts) == 1:
                extracted["district"] = parts[0].title()

    return extracted


def _ascii_district_name(devanagari: str) -> str:
    mapping = {
        "आगरा": "Agra", "कानपुर": "Kanpur", "लखनऊ": "Lucknow", "वाराणसी": "Varanasi",
        "नोएडा": "Noida", "जयपुर": "Jaipur", "मुंबई": "Mumbai", "पुणे": "Pune",
        "सूरत": "Surat", "अहमदाबाद": "Ahmedabad", "बेंगलुरु": "Bengaluru",
        "हैदराबाद": "Hyderabad", "चेन्नई": "Chennai", "कोलकाता": "Kolkata",
        "दिल्ली": "Delhi", "पटना": "Patna", "इंदौर": "Indore",
    }
    return mapping.get(devanagari, devanagari)
