"""End-to-end backend & security tests for MSME Saathi AI."""
from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
_tmp_db = Path(tempfile.gettempdir()) / "msme_saathi_test.db"
os.environ["DATABASE_URL"] = f"sqlite:///{_tmp_db.as_posix()}"
os.environ["LLM_PROVIDER"] = "demo"
os.environ["ALLOW_DEMO_LOGIN"] = "true"
os.environ["SESSION_SECRET"] = "test-only-ephemeral-signing-key-not-for-prod"

from fastapi.testclient import TestClient

from app.database import Base, SessionLocal, engine
from app.main import app
from app.services.seed import seed_database


def _get_client() -> TestClient:
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_database(db)
    finally:
        db.close()
    return TestClient(app)


def _login(client: TestClient, name: str, email: str, lang: str = "en"):
    resp = client.post(
        "/api/v1/auth/demo-login",
        json={"name": name, "email": email, "preferred_language": lang},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["is_demo_session"] is True
    assert "NOT real" in data["note"]
    headers = {"Authorization": f"Bearer {data['access_token']}"}
    return data, headers


def test_health_and_sources():
    client = _get_client()
    r = client.get("/api/v1/health")
    assert r.status_code == 200
    assert r.json()["provider_mode"] == "demo"
    assert r.json()["rag"]["total_chunks"] >= 10

    s = client.get("/api/v1/knowledge/sources")
    assert s.status_code == 200
    assert len(s.json()) == 6


def test_unauthenticated_access_blocked():
    client = _get_client()
    assert client.get("/api/v1/auth/users").status_code == 401
    assert client.get("/api/v1/auth/me").status_code == 401
    assert client.get("/api/v1/businesses/1").status_code == 401
    assert client.get("/api/v1/businesses/user/1").status_code == 401
    assert client.get("/api/v1/checklist/1").status_code == 401
    assert client.get("/api/v1/applications/business/1").status_code == 401
    assert client.post("/api/v1/evaluation/run").status_code == 401
    assert client.get("/api/v1/evaluation/telemetry").status_code == 401
    assert client.post("/api/v1/assistant/chat", json={"business_id": 1, "message": "hi"}).status_code == 401


def test_cross_user_isolation_and_no_enumeration():
    client = _get_client()
    data_a, hdr_a = _login(client, "User A", "user.a@test.local")
    data_b, hdr_b = _login(client, "User B", "user.b@test.local")
    biz_a = data_a["default_business_id"]
    biz_b = data_b["default_business_id"]
    uid_a = data_a["user"]["id"]
    uid_b = data_b["user"]["id"]

    # /auth/users returns ONLY current user (no cross-user email enumeration)
    users_a = client.get("/api/v1/auth/users", headers=hdr_a)
    assert users_a.status_code == 200
    assert len(users_a.json()) == 1
    assert users_a.json()[0]["id"] == uid_a

    # User A creates chat, checklist, and mock application
    chat_a = client.post(
        "/api/v1/assistant/chat",
        headers=hdr_a,
        json={"business_id": biz_a, "message": "Small footwear manufacturing in Agra.", "language": "en", "input_mode": "text"},
    )
    assert chat_a.status_code == 200
    conv_a = chat_a.json()["conversation_id"]

    chk_a = client.get(f"/api/v1/checklist/{biz_a}", headers=hdr_a)
    assert chk_a.status_code == 200
    item_a = chk_a.json()["items"][0]["id"]

    app_a = client.get(f"/api/v1/applications/business/{biz_a}", headers=hdr_a)
    assert app_a.status_code == 200
    app_id_a = app_a.json()["id"]

    # User B MUST get 403 Forbidden on every User A resource
    assert client.get(f"/api/v1/businesses/user/{uid_a}", headers=hdr_b).status_code == 403
    assert client.post("/api/v1/businesses", headers=hdr_b, json={"user_id": uid_a, "business_name": "Spoof"}).status_code == 403
    assert client.get(f"/api/v1/businesses/{biz_a}", headers=hdr_b).status_code == 403
    assert client.patch(f"/api/v1/businesses/{biz_a}", headers=hdr_b, json={"business_name": "Hacked"}).status_code == 403
    assert client.get(f"/api/v1/businesses/{biz_a}/referral", headers=hdr_b).status_code == 403
    assert client.get(f"/api/v1/assistant/conversations/{biz_a}", headers=hdr_b).status_code == 403
    assert client.get(f"/api/v1/assistant/conversations/{conv_a}/messages", headers=hdr_b).status_code == 403
    assert client.post("/api/v1/assistant/chat", headers=hdr_b, json={"business_id": biz_a, "message": "hijack"}).status_code == 403
    assert client.get(f"/api/v1/checklist/{biz_a}", headers=hdr_b).status_code == 403
    assert client.patch(f"/api/v1/checklist/{item_a}", headers=hdr_b, json={"is_available": True}).status_code == 403
    assert client.get(f"/api/v1/applications/business/{biz_a}", headers=hdr_b).status_code == 403
    assert client.post(f"/api/v1/applications/business/{biz_a}/sync", headers=hdr_b).status_code == 403
    assert client.put(f"/api/v1/applications/{app_id_a}", headers=hdr_b, json={"form_data": {"business_name": "Hacked"}}).status_code == 403
    assert client.get(f"/api/v1/applications/{app_id_a}/pdf", headers=hdr_b).status_code == 403

    # User B can still access their own business
    assert client.get(f"/api/v1/businesses/{biz_b}", headers=hdr_b).status_code == 200
    assert uid_a != uid_b


def test_full_end_to_end_journey_and_pdf():
    client = _get_client()
    login, headers = _login(client, "Meera Sharma", "meera@test.local")
    biz_id = login["default_business_id"]

    # Step 1: vague business input in Agra
    c1 = client.post(
        "/api/v1/assistant/chat",
        headers=headers,
        json={
            "business_id": biz_id,
            "message": "I want to start a small footwear manufacturing proprietorship in Agra.",
            "language": "en",
            "input_mode": "voice",
        },
    )
    assert c1.status_code == 200
    data1 = c1.json()
    conv_id = data1["conversation_id"]
    assert data1["business_profile"]["district"] == "Agra"
    assert data1["business_profile"]["business_type"] == "manufacturing"
    assert data1["is_simulated_ai"] is True
    assert len(data1["assistant_message"]["citations"]) >= 1

    # Step 2: provide investment & turnover -> Micro classification
    c2 = client.post(
        "/api/v1/assistant/chat",
        headers=headers,
        json={
            "business_id": biz_id,
            "conversation_id": conv_id,
            "message": "Investment is 40 lakh and annual turnover is 1.5 crore. Business name is Meera Craft Shoes. I have Aadhaar, PAN, bank account and GST exempt.",
            "language": "en",
            "input_mode": "text",
        },
    )
    assert c2.status_code == 200
    bp = c2.json()["business_profile"]
    assert bp["msme_classification"] == "Micro"
    assert bp["investment_lakhs"] == 40.0
    assert bp["turnover_lakhs"] == 150.0

    # Privacy check: full 12-digit Aadhaar is masked to last 4 digits only
    upd = client.patch(f"/api/v1/businesses/{biz_id}", headers=headers, json={"aadhaar_last4": "123456789012"})
    assert upd.status_code == 200
    assert upd.json()["business"]["aadhaar_last4"] == "9012"

    # Checklist
    chk = client.get(f"/api/v1/checklist/{biz_id}", headers=headers)
    assert chk.status_code == 200
    assert chk.json()["total_count"] >= 6

    # Mock Application + PDF (authenticated)
    ma = client.get(f"/api/v1/applications/business/{biz_id}", headers=headers)
    assert ma.status_code == 200
    assert ma.json()["submission_status"] == "MOCK_DRAFT_NOT_SUBMITTED"
    app_id = ma.json()["id"]

    # Unauthenticated PDF download must be blocked
    assert client.get(f"/api/v1/applications/{app_id}/pdf").status_code == 401

    pdf = client.get(f"/api/v1/applications/{app_id}/pdf", headers=headers)
    assert pdf.status_code == 200
    assert pdf.headers["content-type"] == "application/pdf"
    assert pdf.headers["x-submission-status"] == "MOCK_DRAFT_NOT_SUBMITTED"
    assert pdf.content[:4] == b"%PDF"


def test_hindi_and_uap_escalation():
    client = _get_client()
    login, headers = _login(client, "Ramesh", "ramesh@test.local", "hi")
    biz_id = login["default_business_id"]
    resp = client.post(
        "/api/v1/assistant/chat",
        headers=headers,
        json={
            "business_id": biz_id,
            "message": "मेरा छोटा किराना काम है कानपुर में, मेरे पास पैन कार्ड नहीं है।",
            "language": "hi",
            "input_mode": "voice",
        },
    )
    assert resp.status_code == 200
    bp = resp.json()["business_profile"]
    assert bp["detected_journey_code"] == "udyam_assist"
    assert bp["district"] == "Kanpur"
    assert bp["escalation_needed"] is True


def test_question_does_not_falsely_answer_yes_no_field():
    from app.services.extractor import extract_business_fields

    extracted = extract_business_fields(
        "Udyam registration ke liye kitna paisa lagta hai?",
        last_asked_field="has_aadhaar",
    )
    assert "has_aadhaar" not in extracted


def test_demo_login_blocks_account_impersonation():
    client = _get_client()
    from app.models import User

    # 1. Seeded demo user cannot be impersonated by email
    r_seeded = client.post(
        "/api/v1/auth/demo-login",
        json={"name": "Attacker", "email": "demo.owner@msmesaathi.local", "preferred_language": "en"},
    )
    assert r_seeded.status_code == 403
    assert "access_token" not in r_seeded.json()

    # 2. Existing non-demo user cannot be impersonated by email
    db = SessionLocal()
    try:
        real_user = User(name="Real Owner", email="real.owner@company.local", preferred_language="en", is_demo=False)
        db.add(real_user)
        db.commit()
    finally:
        db.close()

    r_real = client.post(
        "/api/v1/auth/demo-login",
        json={"name": "Attacker", "email": "real.owner@company.local", "preferred_language": "en"},
    )
    assert r_real.status_code == 403
    assert "access_token" not in r_real.json()

    # 3. Another fresh demo user cannot be impersonated by email
    victim, _ = _login(client, "Victim", "victim@test.local")
    r_victim = client.post(
        "/api/v1/auth/demo-login",
        json={"name": "Attacker", "email": "victim@test.local", "preferred_language": "en"},
    )
    assert r_victim.status_code == 403
    assert "access_token" not in r_victim.json()

    # 4. Omitting email creates a separate isolated demo account
    iso1 = client.post("/api/v1/auth/demo-login", json={"name": "Guest 1", "preferred_language": "en"})
    iso2 = client.post("/api/v1/auth/demo-login", json={"name": "Guest 2", "preferred_language": "en"})
    assert iso1.status_code == 200 and iso2.status_code == 200
    assert iso1.json()["user"]["id"] != iso2.json()["user"]["id"]
    assert iso1.json()["user"]["id"] != victim["user"]["id"]


def test_demo_login_disabled_when_flag_false(monkeypatch):
    client = _get_client()
    from app.config import get_settings

    settings = get_settings()
    monkeypatch.setattr(settings, "allow_demo_login", False)
    r = client.post("/api/v1/auth/demo-login", json={"name": "Guest", "preferred_language": "en"})
    assert r.status_code == 403
    assert "disabled" in r.json()["detail"].lower()


def test_production_fails_safely_without_session_secret():
    import pytest
    from app.config import Settings

    s_missing = Settings()
    s_missing.app_env = "production"
    s_missing.session_secret = ""
    with pytest.raises(RuntimeError, match="SESSION_SECRET"):
        s_missing.validate_production_security()

    s_short = Settings()
    s_short.app_env = "production"
    s_short.session_secret = "too-short"
    with pytest.raises(RuntimeError, match="SESSION_SECRET"):
        s_short.validate_production_security()

    s_ok = Settings()
    s_ok.app_env = "production"
    s_ok.session_secret = "x" * 32
    s_ok.validate_production_security()  # must not raise


def test_evaluation_suite_all_pass():
    client = _get_client()
    _, headers = _login(client, "Evaluator", "eval@test.local")
    r = client.post("/api/v1/evaluation/run", headers=headers)
    assert r.status_code == 200
    data = r.json()
    failed = [x for x in data["results"] if not x["passed"]]
    assert data["total_tests"] == 34
    assert len(failed) == 0, f"Failed scenarios: {failed}"
    assert data["unsupported_answer_rate"] == 0.0
