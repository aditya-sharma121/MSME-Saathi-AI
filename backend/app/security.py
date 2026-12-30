"""Signed session token authentication & ownership authorization helpers.

NOTE: Demo login issues a signed demo session token for workspace isolation ONLY.
It is NOT real identity verification or government authentication.
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import json
import secrets
import time
from typing import Optional

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from .config import get_settings
from .database import get_db
from .models import BusinessProfile, Conversation, DocumentChecklistItem, MockApplication, User

_bearer = HTTPBearer(auto_error=False)
_EPHEMERAL_SECRET = secrets.token_urlsafe(32)


def _get_signing_key() -> bytes:
    settings = get_settings()
    settings.validate_production_security()
    raw = settings.session_secret or _EPHEMERAL_SECRET
    return raw.encode("utf-8")


def _b64url_encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def _b64url_decode(data: str) -> bytes:
    padding = "=" * (-len(data) % 4)
    return base64.urlsafe_b64decode(data + padding)


def create_session_token(user: User) -> str:
    settings = get_settings()
    now = int(time.time())
    payload = {
        "sub": user.id,
        "email": user.email,
        "is_demo": bool(user.is_demo),
        "iat": now,
        "exp": now + (settings.session_ttl_hours * 3600),
    }
    payload_bytes = json.dumps(payload, separators=(",", ":")).encode("utf-8")
    payload_b64 = _b64url_encode(payload_bytes)
    sig = hmac.new(_get_signing_key(), payload_b64.encode("ascii"), hashlib.sha256).digest()
    return f"{payload_b64}.{_b64url_encode(sig)}"


def verify_session_token(token: str) -> Optional[dict]:
    if not token or "." not in token:
        return None
    parts = token.split(".")
    if len(parts) != 2:
        return None
    payload_b64, sig_b64 = parts
    expected_sig = hmac.new(_get_signing_key(), payload_b64.encode("ascii"), hashlib.sha256).digest()
    try:
        actual_sig = _b64url_decode(sig_b64)
    except Exception:
        return None
    if not hmac.compare_digest(expected_sig, actual_sig):
        return None
    try:
        payload = json.loads(_b64url_decode(payload_b64).decode("utf-8"))
    except Exception:
        return None
    if int(payload.get("exp", 0)) < int(time.time()):
        return None
    return payload


def get_optional_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(_bearer),
    db: Session = Depends(get_db),
) -> Optional[User]:
    if not credentials or credentials.scheme.lower() != "bearer":
        return None
    payload = verify_session_token(credentials.credentials)
    if not payload or "sub" not in payload:
        return None
    return db.query(User).filter_by(id=int(payload["sub"])).first()


def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(_bearer),
    db: Session = Depends(get_db),
) -> User:
    if not credentials or credentials.scheme.lower() != "bearer":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required. Provide a valid Bearer session token.",
        )
    payload = verify_session_token(credentials.credentials)
    if not payload or "sub" not in payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired session token.",
        )
    user = db.query(User).filter_by(id=int(payload["sub"])).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Session user no longer exists.",
        )
    return user


def assert_business_owner(db: Session, business_id: int, current_user: User) -> BusinessProfile:
    biz = db.query(BusinessProfile).filter_by(id=business_id).first()
    if not biz:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Business profile not found")
    if biz.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Forbidden: you do not have permission to access this business profile.",
        )
    return biz


def assert_conversation_owner(db: Session, conversation_id: int, current_user: User) -> Conversation:
    conv = db.query(Conversation).filter_by(id=conversation_id).first()
    if not conv:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found")
    biz = db.query(BusinessProfile).filter_by(id=conv.business_id).first()
    if not biz or biz.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Forbidden: you do not have permission to access this conversation.",
        )
    return conv


def assert_checklist_owner(db: Session, item_id: int, current_user: User) -> DocumentChecklistItem:
    item = db.query(DocumentChecklistItem).filter_by(id=item_id).first()
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Checklist item not found")
    biz = db.query(BusinessProfile).filter_by(id=item.business_id).first()
    if not biz or biz.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Forbidden: you do not have permission to modify this checklist item.",
        )
    return item


def assert_application_owner(db: Session, application_id: int, current_user: User) -> MockApplication:
    app_rec = db.query(MockApplication).filter_by(id=application_id).first()
    if not app_rec:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Mock application not found")
    biz = db.query(BusinessProfile).filter_by(id=app_rec.business_id).first()
    if not biz or biz.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Forbidden: you do not have permission to access this mock application.",
        )
    return app_rec
