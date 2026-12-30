"""Relational SQLAlchemy models for MSME Saathi AI (12 tables)."""
from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import (
    JSON,
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship

from ..database import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False)
    email = Column(String(200), unique=True, index=True, nullable=True)
    preferred_language = Column(String(20), default="en", nullable=False)  # en | hi | hinglish
    is_demo = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    businesses = relationship("BusinessProfile", back_populates="owner", cascade="all, delete-orphan")


class ServiceJourney(Base):
    __tablename__ = "service_journeys"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(80), unique=True, index=True, nullable=False)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    authority = Column(String(200), nullable=False)
    official_portal_url = Column(String(500), nullable=False)
    status = Column(String(40), default="provisional", nullable=False)  # provisional | verified | referral_only
    is_supported = Column(Boolean, default=True, nullable=False)
    fee_info = Column(String(200), nullable=False)
    applicable_conditions = Column(JSON, default=list, nullable=False)
    next_steps = Column(JSON, default=list, nullable=False)
    escalation_guidance = Column(Text, nullable=True)
    source_code = Column(String(80), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    requirements = relationship("JourneyRequirement", back_populates="journey", cascade="all, delete-orphan")


class JourneyRequirement(Base):
    __tablename__ = "journey_requirements"

    id = Column(Integer, primary_key=True, index=True)
    journey_id = Column(Integer, ForeignKey("service_journeys.id", ondelete="CASCADE"), nullable=False, index=True)
    field_key = Column(String(80), nullable=False)
    label = Column(String(200), nullable=False)
    category = Column(String(40), default="information", nullable=False)  # information | document | condition
    is_mandatory = Column(Boolean, default=True, nullable=False)
    condition_note = Column(Text, nullable=True)
    why_needed = Column(Text, nullable=False)
    question_en = Column(Text, nullable=True)
    question_hi = Column(Text, nullable=True)
    question_hinglish = Column(Text, nullable=True)
    source_code = Column(String(80), nullable=True)
    sort_order = Column(Integer, default=0, nullable=False)

    journey = relationship("ServiceJourney", back_populates="requirements")

    __table_args__ = (UniqueConstraint("journey_id", "field_key", name="uq_journey_field"),)


class BusinessProfile(Base):
    __tablename__ = "business_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    business_name = Column(String(200), nullable=True)
    owner_name = Column(String(150), nullable=True)
    business_type = Column(String(80), nullable=True)  # manufacturing | services | trading
    entity_constitution = Column(String(100), nullable=True)  # proprietorship | partnership | llp | pvt_ltd | huf | cooperative | other
    state = Column(String(100), nullable=True)
    district = Column(String(100), nullable=True)
    pin_code = Column(String(10), nullable=True)
    business_activity = Column(Text, nullable=True)
    nic_category_hint = Column(String(200), nullable=True)

    # Financial / size information (in INR Lakhs for uniform comparison; 100 Lakh = 1 Crore)
    investment_lakhs = Column(Float, nullable=True)
    turnover_lakhs = Column(Float, nullable=True)
    employee_count = Column(Integer, nullable=True)
    msme_classification = Column(String(60), nullable=True)  # Micro | Small | Medium | Exceeds MSME | Pending

    # Document / ID readiness booleans (never invent; None = unknown)
    has_aadhaar = Column(Boolean, nullable=True)
    has_pan = Column(Boolean, nullable=True)
    has_gstin = Column(Boolean, nullable=True)
    is_gst_mandatory = Column(Boolean, nullable=True)
    has_bank_account = Column(Boolean, nullable=True)

    # Masked / draft fields for mock application only (never store full Aadhaar!)
    aadhaar_last4 = Column(String(4), nullable=True)
    pan_masked_or_draft = Column(String(20), nullable=True)
    gstin_draft = Column(String(20), nullable=True)
    bank_ifsc = Column(String(20), nullable=True)
    bank_account_last4 = Column(String(8), nullable=True)
    commencement_date = Column(String(30), nullable=True)
    social_category = Column(String(40), nullable=True)  # General | OBC | SC | ST | Prefer not to say

    registration_requirement = Column(Text, nullable=True)
    detected_journey_code = Column(String(80), nullable=True)
    journey_confidence = Column(Float, nullable=True)
    journey_reason = Column(Text, nullable=True)
    unresolved_questions = Column(JSON, default=list, nullable=False)
    missing_fields = Column(JSON, default=list, nullable=False)
    available_fields = Column(JSON, default=list, nullable=False)
    out_of_scope_requests = Column(JSON, default=list, nullable=False)
    escalation_needed = Column(Boolean, default=False, nullable=False)
    escalation_reason = Column(Text, nullable=True)

    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    owner = relationship("User", back_populates="businesses")
    conversations = relationship("Conversation", back_populates="business", cascade="all, delete-orphan")
    checklist_items = relationship("DocumentChecklistItem", back_populates="business", cascade="all, delete-orphan")
    mock_applications = relationship("MockApplication", back_populates="business", cascade="all, delete-orphan")
    workflow_progress = relationship("WorkflowProgress", back_populates="business", uselist=False, cascade="all, delete-orphan")


class Conversation(Base):
    __tablename__ = "conversations"

    id = Column(Integer, primary_key=True, index=True)
    business_id = Column(Integer, ForeignKey("business_profiles.id", ondelete="CASCADE"), nullable=False, index=True)
    language = Column(String(20), default="en", nullable=False)
    title = Column(String(200), default="MSME Registration Session", nullable=False)
    status = Column(String(30), default="active", nullable=False)
    asked_field_keys = Column(JSON, default=list, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    business = relationship("BusinessProfile", back_populates="conversations")
    messages = relationship(
        "ConversationMessage",
        back_populates="conversation",
        cascade="all, delete-orphan",
        order_by="ConversationMessage.id",
    )


class ConversationMessage(Base):
    __tablename__ = "conversation_messages"

    id = Column(Integer, primary_key=True, index=True)
    conversation_id = Column(Integer, ForeignKey("conversations.id", ondelete="CASCADE"), nullable=False, index=True)
    role = Column(String(20), nullable=False)  # user | assistant | system
    content = Column(Text, nullable=False)
    language = Column(String(20), default="en", nullable=False)
    input_mode = Column(String(20), default="text", nullable=False)  # text | voice
    provider_mode = Column(String(30), nullable=True)  # demo | groq | openai
    extracted_fields = Column(JSON, default=dict, nullable=False)
    missing_fields_snapshot = Column(JSON, default=list, nullable=False)
    citations = Column(JSON, default=list, nullable=False)
    next_question_field = Column(String(80), nullable=True)
    uncertainty_flag = Column(Boolean, default=False, nullable=False)
    latency_ms = Column(Float, nullable=True)
    estimated_tokens = Column(Integer, nullable=True)
    estimated_cost_usd = Column(Float, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    conversation = relationship("Conversation", back_populates="messages")


class SourceDocument(Base):
    __tablename__ = "source_documents"

    id = Column(Integer, primary_key=True, index=True)
    source_code = Column(String(80), unique=True, index=True, nullable=False)
    title = Column(String(300), nullable=False)
    authority = Column(String(200), nullable=False)
    official_url = Column(String(500), nullable=False)
    document_type = Column(String(80), nullable=False)  # notification | portal | faq | guideline
    published_date = Column(String(40), nullable=True)
    verification_status = Column(String(40), default="verified_official", nullable=False)
    summary = Column(Text, nullable=False)
    tags = Column(JSON, default=list, nullable=False)
    chunks = Column(JSON, default=list, nullable=False)  # list of {chunk_id, section, text}
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    evidences = relationship("EvidenceReference", back_populates="source", cascade="all, delete-orphan")


class EvidenceReference(Base):
    __tablename__ = "evidence_references"

    id = Column(Integer, primary_key=True, index=True)
    source_id = Column(Integer, ForeignKey("source_documents.id", ondelete="CASCADE"), nullable=False, index=True)
    business_id = Column(Integer, ForeignKey("business_profiles.id", ondelete="SET NULL"), nullable=True, index=True)
    query_text = Column(Text, nullable=False)
    chunk_id = Column(String(100), nullable=False)
    excerpt = Column(Text, nullable=False)
    relevance_score = Column(Float, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    source = relationship("SourceDocument", back_populates="evidences")


class DocumentChecklistItem(Base):
    __tablename__ = "document_checklist_items"

    id = Column(Integer, primary_key=True, index=True)
    business_id = Column(Integer, ForeignKey("business_profiles.id", ondelete="CASCADE"), nullable=False, index=True)
    item_key = Column(String(80), nullable=False)
    document_name = Column(String(250), nullable=False)
    why_needed = Column(Text, nullable=False)
    requirement_status = Column(String(30), default="mandatory", nullable=False)  # mandatory | conditional | recommended
    condition_note = Column(Text, nullable=True)
    verification_status = Column(String(40), default="verified_rule", nullable=False)  # verified_rule | evidence_pending
    is_available = Column(Boolean, default=False, nullable=False)
    user_notes = Column(Text, nullable=True)
    source_title = Column(String(300), nullable=True)
    source_url = Column(String(500), nullable=True)
    source_code = Column(String(80), nullable=True)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    business = relationship("BusinessProfile", back_populates="checklist_items")

    __table_args__ = (UniqueConstraint("business_id", "item_key", name="uq_business_doc_item"),)


class MockApplication(Base):
    __tablename__ = "mock_applications"

    id = Column(Integer, primary_key=True, index=True)
    business_id = Column(Integer, ForeignKey("business_profiles.id", ondelete="CASCADE"), nullable=False, index=True)
    reference_code = Column(String(60), unique=True, index=True, nullable=False)
    journey_code = Column(String(80), nullable=False)
    submission_status = Column(String(60), default="MOCK_DRAFT_NOT_SUBMITTED", nullable=False)
    form_data = Column(JSON, default=dict, nullable=False)
    missing_required_fields = Column(JSON, default=list, nullable=False)
    validation_errors = Column(JSON, default=list, nullable=False)
    is_valid = Column(Boolean, default=False, nullable=False)
    pdf_generated_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    business = relationship("BusinessProfile", back_populates="mock_applications")


class WorkflowProgress(Base):
    __tablename__ = "workflow_progress"

    id = Column(Integer, primary_key=True, index=True)
    business_id = Column(Integer, ForeignKey("business_profiles.id", ondelete="CASCADE"), unique=True, nullable=False)
    current_step = Column(Integer, default=1, nullable=False)
    completion_percent = Column(Integer, default=10, nullable=False)
    step_statuses = Column(JSON, default=dict, nullable=False)
    next_recommended_action = Column(Text, nullable=True)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    business = relationship("BusinessProfile", back_populates="workflow_progress")


class EvaluationRun(Base):
    __tablename__ = "evaluation_runs"

    id = Column(Integer, primary_key=True, index=True)
    total_tests = Column(Integer, nullable=False)
    passed_tests = Column(Integer, nullable=False)
    failed_tests = Column(Integer, nullable=False)
    avg_latency_ms = Column(Float, nullable=False)
    source_retrieval_rate = Column(Float, nullable=False)
    unsupported_answer_rate = Column(Float, nullable=False)
    total_estimated_cost_usd = Column(Float, nullable=False)
    provider_mode = Column(String(30), nullable=False)
    results = Column(JSON, default=list, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
