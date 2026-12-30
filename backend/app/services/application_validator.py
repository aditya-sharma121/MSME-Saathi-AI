"""Validation logic for editable Mock Application drafts."""
from __future__ import annotations

import re
from typing import Any, Dict, List, Tuple

REQUIRED_FIELDS: List[Tuple[str, str]] = [
    ("business_name", "Enterprise / Business Name"),
    ("owner_name", "Owner / Authorized Signatory Name"),
    ("business_type", "Business Type (manufacturing / services / trading)"),
    ("entity_constitution", "Organisation Type"),
    ("state", "State / UT"),
    ("district", "District"),
    ("pin_code", "PIN Code (6 digits)"),
    ("business_activity", "Main Business Activity"),
    ("investment_lakhs", "Investment in Plant & Machinery (INR Lakh)"),
    ("turnover_lakhs", "Annual Turnover excl. Exports (INR Lakh)"),
    ("employee_count", "Number of Employees"),
]

PAN_RE = re.compile(r"^[A-Z]{5}[0-9]{4}[A-Z]$")
IFSC_RE = re.compile(r"^[A-Z]{4}0[A-Z0-9]{6}$")
PIN_RE = re.compile(r"^[1-9][0-9]{5}$")
GSTIN_RE = re.compile(r"^[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z][1-9A-Z]Z[0-9A-Z]$")


def validate_mock_application_data(form_data: Dict[str, Any]) -> Tuple[List[Dict[str, str]], List[Dict[str, str]], bool]:
    """Returns (validation_errors, missing_required_fields, is_valid)."""
    missing: List[Dict[str, str]] = []
    errors: List[Dict[str, str]] = []

    for key, label in REQUIRED_FIELDS:
        val = form_data.get(key)
        if val is None or str(val).strip() == "":
            missing.append({"field_key": key, "label": label})

    pin = str(form_data.get("pin_code") or "").strip()
    if pin and not PIN_RE.match(pin):
        errors.append({"field": "pin_code", "message": "PIN code must be a valid 6-digit Indian postal code."})

    pan = str(form_data.get("pan_masked_or_draft") or "").strip().upper()
    if pan and "X" not in pan and not PAN_RE.match(pan):
        errors.append({"field": "pan_masked_or_draft", "message": "PAN format must be 5 letters, 4 digits, 1 letter (e.g., ABCDE1234F) or masked with X."})

    ifsc = str(form_data.get("bank_ifsc") or "").strip().upper()
    if ifsc and not IFSC_RE.match(ifsc):
        errors.append({"field": "bank_ifsc", "message": "IFSC must be 11 characters (e.g., SBIN0001234)."})

    gstin = str(form_data.get("gstin_draft") or "").strip().upper()
    if gstin and not GSTIN_RE.match(gstin):
        errors.append({"field": "gstin_draft", "message": "GSTIN must be a valid 15-character alphanumeric identifier."})

    aadhaar4 = str(form_data.get("aadhaar_last4") or "").strip()
    if aadhaar4 and not re.match(r"^[0-9]{4}$", aadhaar4):
        errors.append({"field": "aadhaar_last4", "message": "For privacy, enter ONLY the last 4 digits of Aadhaar."})

    for num_key in ("investment_lakhs", "turnover_lakhs"):
        v = form_data.get(num_key)
        if v is not None and str(v).strip() != "":
            try:
                f = float(v)
                if f < 0:
                    errors.append({"field": num_key, "message": "Amount cannot be negative."})
            except (ValueError, TypeError):
                errors.append({"field": num_key, "message": "Must be a valid number in INR Lakhs."})

    emp = form_data.get("employee_count")
    if emp is not None and str(emp).strip() != "":
        try:
            ei = int(emp)
            if ei < 0:
                errors.append({"field": "employee_count", "message": "Employee count cannot be negative."})
        except (ValueError, TypeError):
            errors.append({"field": "employee_count", "message": "Employee count must be a whole number."})

    is_valid = len(missing) == 0 and len(errors) == 0
    return errors, missing, is_valid
