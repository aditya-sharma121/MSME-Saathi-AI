"""End-to-end backend tests for MSME Saathi AI."""
from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
_tmp_db = Path(tempfile.gettempdir()) / "msme_saathi_test.db"
os.environ["DATABASE_URL"] = f"sqlite:///{_tmp_db.as_posix()}"
os.environ["LLM_PROVIDER"] = "demo"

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


def test_health_and_sources():
    client = _get_client()
    r = client.get("/api/v1/health")
    assert r.status_code == 200
    assert r.json()["provider_mode"] == "demo"
    assert r.json()["rag"]["total_chunks"] >= 10

    s = client.get("/api/v1/knowledge/sources")
    assert s.status_code == 200
    assert len(s.json()) == 6


def test_full_end_to_end_journey_and_pdf():
    client = _get_client()
    # Demo login
    login = client.post(
        "/api/v1/auth/demo-login",
        json={"name": "Meera Sharma", "email": "meera@test.local", "preferred_language": "en"},
    )
    assert login.status_code == 200
    biz_id = login.json()["default_business_id"]

    # Step 1: vague business input in Agra
    c1 = client.post(
        "/api/v1/assistant/chat",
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

    # Checklist
    chk = client.get(f"/api/v1/checklist/{biz_id}")
    assert chk.status_code == 200
    assert chk.json()["total_count"] >= 6

    # Mock Application + PDF
    ma = client.get(f"/api/v1/applications/business/{biz_id}")
    assert ma.status_code == 200
    assert ma.json()["submission_status"] == "MOCK_DRAFT_NOT_SUBMITTED"
    app_id = ma.json()["id"]

    pdf = client.get(f"/api/v1/applications/{app_id}/pdf")
    assert pdf.status_code == 200
    assert pdf.headers["content-type"] == "application/pdf"
    assert pdf.headers["x-submission-status"] == "MOCK_DRAFT_NOT_SUBMITTED"
    assert pdf.content[:4] == b"%PDF"


def test_hindi_and_uap_escalation():
    client = _get_client()
    login = client.post(
        "/api/v1/auth/demo-login",
        json={"name": "Ramesh", "email": "ramesh@test.local", "preferred_language": "hi"},
    )
    biz_id = login.json()["default_business_id"]
    resp = client.post(
        "/api/v1/assistant/chat",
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


def test_evaluation_suite_all_pass():
    client = _get_client()
    r = client.post("/api/v1/evaluation/run")
    assert r.status_code == 200
    data = r.json()
    failed = [x for x in data["results"] if not x["passed"]]
    assert data["total_tests"] >= 30
    assert len(failed) == 0, f"Failed scenarios: {failed}"
    assert data["unsupported_answer_rate"] == 0.0
