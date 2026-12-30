"""Pydantic schemas for MSME Saathi AI REST APIs."""
from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ConfigDict, Field


# ---------- Auth / Users ----------
class DemoLoginRequest(BaseModel):
    name: str = Field(default="Rajesh Kumar", min_length=1, max_length=120)
    email: Optional[str] = Field(default=None, max_length=200)
    preferred_language: str = Field(default="en", pattern="^(en|hi|hinglish)$")


class UserOut(BaseModel):
    id: int
    name: str
    email: Optional[str] = None
    preferred_language: str
    is_demo: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ---------- Business Profile ----------
class BusinessCreateRequest(BaseModel):
    user_id: int
    business_name: Optional[str] = None
    owner_name: Optional[str] = None


class BusinessUpdateRequest(BaseModel):
    business_name: Optional[str] = None
    owner_name: Optional[str] = None
    business_type: Optional[str] = None
    entity_constitution: Optional[str] = None
    state: Optional[str] = None
    district: Optional[str] = None
    pin_code: Optional[str] = None
    business_activity: Optional[str] = None
    nic_category_hint: Optional[str] = None
    investment_lakhs: Optional[float] = None
    turnover_lakhs: Optional[float] = None
    employee_count: Optional[int] = None
    has_aadhaar: Optional[bool] = None
    has_pan: Optional[bool] = None
    has_gstin: Optional[bool] = None
    is_gst_mandatory: Optional[bool] = None
    has_bank_account: Optional[bool] = None
    aadhaar_last4: Optional[str] = None
    pan_masked_or_draft: Optional[str] = None
    gstin_draft: Optional[str] = None
    bank_ifsc: Optional[str] = None
    bank_account_last4: Optional[str] = None
    commencement_date: Optional[str] = None
    social_category: Optional[str] = None
    registration_requirement: Optional[str] = None


class BusinessOut(BaseModel):
    id: int
    user_id: int
    business_name: Optional[str] = None
    owner_name: Optional[str] = None
    business_type: Optional[str] = None
    entity_constitution: Optional[str] = None
    state: Optional[str] = None
    district: Optional[str] = None
    pin_code: Optional[str] = None
    business_activity: Optional[str] = None
    nic_category_hint: Optional[str] = None
    investment_lakhs: Optional[float] = None
    turnover_lakhs: Optional[float] = None
    employee_count: Optional[int] = None
    msme_classification: Optional[str] = None
    has_aadhaar: Optional[bool] = None
    has_pan: Optional[bool] = None
    has_gstin: Optional[bool] = None
    is_gst_mandatory: Optional[bool] = None
    has_bank_account: Optional[bool] = None
    aadhaar_last4: Optional[str] = None
    pan_masked_or_draft: Optional[str] = None
    gstin_draft: Optional[str] = None
    bank_ifsc: Optional[str] = None
    bank_account_last4: Optional[str] = None
    commencement_date: Optional[str] = None
    social_category: Optional[str] = None
    registration_requirement: Optional[str] = None
    detected_journey_code: Optional[str] = None
    journey_confidence: Optional[float] = None
    journey_reason: Optional[str] = None
    unresolved_questions: List[str] = Field(default_factory=list)
    missing_fields: List[Dict[str, Any]] = Field(default_factory=list)
    available_fields: List[str] = Field(default_factory=list)
    out_of_scope_requests: List[str] = Field(default_factory=list)
    escalation_needed: bool = False
    escalation_reason: Optional[str] = None
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ---------- Assistant / Conversation ----------
class ChatRequest(BaseModel):
    business_id: int
    conversation_id: Optional[int] = None
    message: str = Field(..., min_length=1, max_length=3000)
    language: str = Field(default="en", pattern="^(en|hi|hinglish)$")
    input_mode: str = Field(default="text", pattern="^(text|voice)$")


class CitationOut(BaseModel):
    source_code: str
    title: str
    authority: str
    official_url: str
    chunk_id: str
    section: str
    excerpt: str
    score: float


class MessageOut(BaseModel):
    id: int
    conversation_id: int
    role: str
    content: str
    language: str
    input_mode: str
    provider_mode: Optional[str] = None
    extracted_fields: Dict[str, Any] = Field(default_factory=dict)
    missing_fields_snapshot: List[Dict[str, Any]] = Field(default_factory=list)
    citations: List[Dict[str, Any]] = Field(default_factory=list)
    next_question_field: Optional[str] = None
    uncertainty_flag: bool = False
    latency_ms: Optional[float] = None
    estimated_tokens: Optional[int] = None
    estimated_cost_usd: Optional[float] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ChatResponse(BaseModel):
    conversation_id: int
    user_message: MessageOut
    assistant_message: MessageOut
    business_profile: BusinessOut
    journey_summary: Dict[str, Any]
    workflow_progress: Dict[str, Any]
    provider_mode: str
    is_simulated_ai: bool


# ---------- Knowledge Base ----------
class SourceDocumentOut(BaseModel):
    id: int
    source_code: str
    title: str
    authority: str
    official_url: str
    document_type: str
    published_date: Optional[str] = None
    verification_status: str
    summary: str
    tags: List[str]
    chunks: List[Dict[str, Any]]

    model_config = ConfigDict(from_attributes=True)


class RAGSearchRequest(BaseModel):
    query: str = Field(..., min_length=2, max_length=500)
    top_k: int = Field(default=4, ge=1, le=10)
    business_id: Optional[int] = None


# ---------- Checklist ----------
class ChecklistToggleRequest(BaseModel):
    is_available: bool
    user_notes: Optional[str] = None


class ChecklistItemOut(BaseModel):
    id: int
    business_id: int
    item_key: str
    document_name: str
    why_needed: str
    requirement_status: str
    condition_note: Optional[str] = None
    verification_status: str
    is_available: bool
    user_notes: Optional[str] = None
    source_title: Optional[str] = None
    source_url: Optional[str] = None
    source_code: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


# ---------- Mock Application ----------
class MockApplicationUpdateRequest(BaseModel):
    form_data: Dict[str, Any]


class MockApplicationOut(BaseModel):
    id: int
    business_id: int
    reference_code: str
    journey_code: str
    submission_status: str
    form_data: Dict[str, Any]
    missing_required_fields: List[Dict[str, Any]]
    validation_errors: List[Dict[str, Any]]
    is_valid: bool
    pdf_generated_at: Optional[datetime] = None
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ---------- Evaluation ----------
class EvaluationRunOut(BaseModel):
    id: int
    total_tests: int
    passed_tests: int
    failed_tests: int
    avg_latency_ms: float
    source_retrieval_rate: float
    unsupported_answer_rate: float
    total_estimated_cost_usd: float
    provider_mode: str
    results: List[Dict[str, Any]]
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
