"""Conversational Voice/Text AI Assistant router."""
from __future__ import annotations

import time
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import BusinessProfile, Conversation, ConversationMessage, User
from ..schemas import BusinessOut, ChatRequest, ChatResponse, MessageOut
from ..security import assert_business_owner, assert_conversation_owner, get_current_user
from ..services.checklist_service import sync_checklist_for_business
from ..services.extractor import detect_language, extract_business_fields
from ..services.journey_engine import (
    apply_extracted_fields,
    build_deterministic_grounded_reply,
    evaluate_journey_and_gaps,
    pick_next_question,
    update_workflow_progress,
)
from ..services.llm_provider import get_llm_provider
from ..services.rag_engine import get_rag_engine
from .business import _serialize_journey, _serialize_progress

router = APIRouter(prefix="/assistant", tags=["Voice & AI Assistant"])


@router.get("/conversations/{business_id}", response_model=List[dict])
def list_conversations(
    business_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    assert_business_owner(db, business_id, current_user)
    convs = (
        db.query(Conversation)
        .filter_by(business_id=business_id)
        .order_by(Conversation.updated_at.desc())
        .all()
    )
    return [
        {
            "id": c.id,
            "business_id": c.business_id,
            "language": c.language,
            "title": c.title,
            "message_count": len(c.messages),
            "updated_at": c.updated_at.isoformat(),
        }
        for c in convs
    ]


@router.get("/conversations/{conversation_id}/messages", response_model=List[MessageOut])
def get_conversation_messages(
    conversation_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    conv = assert_conversation_owner(db, conversation_id, current_user)
    return conv.messages


@router.post("/chat", response_model=ChatResponse)
async def chat_with_assistant(
    payload: ChatRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    t_start = time.perf_counter()
    biz = assert_business_owner(db, payload.business_id, current_user)

    conv = None
    if payload.conversation_id:
        conv = assert_conversation_owner(db, payload.conversation_id, current_user)
        if conv.business_id != biz.id:
            raise HTTPException(status_code=403, detail="Forbidden: conversation does not belong to this business.")
    if not conv:
        conv = Conversation(
            business_id=biz.id,
            language=payload.language,
            title=f"Session — {biz.business_name or 'New MSME Inquiry'}",
            asked_field_keys=[],
        )
        db.add(conv)
        db.flush()

    last_asked = None
    if conv.messages:
        for m in reversed(conv.messages):
            if m.role == "assistant" and m.next_question_field:
                last_asked = m.next_question_field
                break

    det_lang = detect_language(payload.message, payload.language)
    conv.language = det_lang

    # Save user message
    user_msg = ConversationMessage(
        conversation_id=conv.id,
        role="user",
        content=payload.message,
        language=det_lang,
        input_mode=payload.input_mode,
    )
    db.add(user_msg)
    db.flush()

    # Extract structured details without inventing values
    extracted = extract_business_fields(payload.message, last_asked_field=last_asked)
    applied = apply_extracted_fields(biz, extracted)

    # Run transparent journey detection + missing info check
    journey, missing, _ = evaluate_journey_and_gaps(db, biz, payload.message)
    sync_checklist_for_business(db, biz)

    # Retrieve verified official government evidence via RAG
    rag = get_rag_engine()
    rag_query = f"{payload.message} {biz.business_type or ''} {biz.business_activity or ''}".strip()
    citations = rag.search(rag_query, top_k=3, db=db, business_id=biz.id)

    # Determine next unasked missing question
    asked_keys = list(conv.asked_field_keys or [])
    next_field, next_q = (None, None)
    if biz.detected_journey_code != "unsupported_referral":
        next_field, next_q = pick_next_question(missing, asked_keys, det_lang)
        if next_field and next_field not in asked_keys:
            asked_keys.append(next_field)
            conv.asked_field_keys = asked_keys

    missing_mandatory_count = sum(1 for m in missing if m.get("is_mandatory"))
    det_reply, uncertainty_flag = build_deterministic_grounded_reply(
        payload.message,
        det_lang,
        biz,
        journey,
        applied,
        citations,
        next_q,
        missing_mandatory_count,
    )

    llm = get_llm_provider()
    profile_summary = {
        "business_name": biz.business_name,
        "business_type": biz.business_type,
        "entity_constitution": biz.entity_constitution,
        "state": biz.state,
        "district": biz.district,
        "business_activity": biz.business_activity,
        "investment_lakhs": biz.investment_lakhs,
        "turnover_lakhs": biz.turnover_lakhs,
        "msme_classification": biz.msme_classification,
        "has_aadhaar": biz.has_aadhaar,
        "has_pan": biz.has_pan,
        "has_gstin": biz.has_gstin,
        "detected_journey": biz.detected_journey_code,
    }
    reply_text, provider_used, est_tokens, est_cost, _ = await llm.generate_grounded_reply(
        user_message=payload.message,
        language=det_lang,
        profile_summary=profile_summary,
        citations=citations,
        next_question=next_q,
        deterministic_reply=det_reply,
    )

    total_latency_ms = round((time.perf_counter() - t_start) * 1000, 2)
    assistant_msg = ConversationMessage(
        conversation_id=conv.id,
        role="assistant",
        content=reply_text,
        language=det_lang,
        input_mode="text",
        provider_mode=provider_used,
        extracted_fields=applied,
        missing_fields_snapshot=missing,
        citations=citations,
        next_question_field=next_field,
        uncertainty_flag=uncertainty_flag,
        latency_ms=total_latency_ms,
        estimated_tokens=est_tokens,
        estimated_cost_usd=est_cost,
    )
    db.add(assistant_msg)
    prog = update_workflow_progress(db, biz)
    db.commit()
    db.refresh(user_msg)
    db.refresh(assistant_msg)
    db.refresh(biz)

    return ChatResponse(
        conversation_id=conv.id,
        user_message=MessageOut.model_validate(user_msg),
        assistant_message=MessageOut.model_validate(assistant_msg),
        business_profile=BusinessOut.model_validate(biz),
        journey_summary=_serialize_journey(journey, biz),
        workflow_progress=_serialize_progress(prog),
        provider_mode=provider_used,
        is_simulated_ai=(provider_used.startswith("demo")),
    )
