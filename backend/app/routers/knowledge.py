"""Government Knowledge Base (RAG) router."""
from __future__ import annotations

from typing import List, Optional

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import EvidenceReference, SourceDocument, User
from ..schemas import RAGSearchRequest, SourceDocumentOut
from ..security import assert_business_owner, get_optional_user
from ..services.rag_engine import get_rag_engine

router = APIRouter(prefix="/knowledge", tags=["Knowledge Base (RAG)"])


@router.get("/sources", response_model=List[SourceDocumentOut])
def list_sources(db: Session = Depends(get_db)):
    return db.query(SourceDocument).order_by(SourceDocument.id.asc()).all()


@router.post("/search", response_model=dict)
def search_knowledge(
    payload: RAGSearchRequest,
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    verified_biz_id: Optional[int] = None
    if payload.business_id is not None and current_user is not None:
        biz = assert_business_owner(db, payload.business_id, current_user)
        verified_biz_id = biz.id
    rag = get_rag_engine()
    results = rag.search(payload.query, top_k=payload.top_k, db=db, business_id=verified_biz_id)
    db.commit()
    return {
        "query": payload.query,
        "count": len(results),
        "backend": rag.stats()["backend"],
        "results": results,
        "evidence_note": (
            "Retrieved strictly from verified official government source documents."
            if results
            else "No sufficiently relevant verified evidence found. Do not guess government rules."
        ),
    }


@router.get("/stats", response_model=dict)
def knowledge_stats(db: Session = Depends(get_db)):
    rag = get_rag_engine()
    return {
        **rag.stats(),
        "db_source_count": db.query(SourceDocument).count(),
        "evidence_logs_count": db.query(EvidenceReference).count(),
    }
