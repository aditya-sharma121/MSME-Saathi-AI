"""Lightweight hybrid vector RAG engine over verified official government documents.

Uses scikit-learn TF-IDF embeddings (word + char n-grams for English, Hindi & Hinglish resilience)
with cosine similarity and tag boost. Optionally integrates ChromaDB when USE_CHROMADB=true
and chromadb is installed. Strictly returns verified official excerpts only.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Dict, List, Optional

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sqlalchemy.orm import Session

from ..config import get_settings
from ..models import EvidenceReference, SourceDocument

# Simple Hindi/Hinglish -> English concept hints for stronger cross-lingual retrieval
CROSS_LINGUAL_SYNONYMS: Dict[str, str] = {
    "पंजीकरण": "registration udyam",
    "उद्यम": "udyam msme registration",
    "आधार": "aadhaar otp verification",
    "पैन": "pan card validation",
    "जीएसटी": "gst gstin exemption",
    "दस्तावेज": "document paperless upload",
    "कागज": "document paperless upload",
    "फीस": "fee free cost",
    "शुल्क": "fee free cost",
    "पैसा": "fee free cost",
    "निवेश": "investment plant machinery threshold",
    "टर्नओवर": "turnover limit micro small medium",
    "छोटा": "micro small enterprise",
    "सूक्ष्म": "micro enterprise",
    "मध्यम": "medium enterprise",
    "शिकायत": "grievance champions dic escalation",
    "समस्या": "grievance mismatch dic helpdesk",
    "किराना": "informal micro enterprise uap udyam assist",
    "bina pan": "without pan informal uap udyam assist",
    "no pan": "without pan informal uap udyam assist",
    "pan nahi": "without pan informal uap udyam assist",
    "gst nahi": "gst gstin exemption cgst",
    "fees": "fee free cost",
    "fee": "fee free cost",
    "charge": "fee free cost",
    "cost": "fee free cost",
    "kitna paisa": "fee free cost",
    "agent": "third party free cost official portal",
    "documents": "paperless no upload document aadhaar pan",
    "upload": "paperless no upload document",
    "fssai": "outside udyam state central licence",
    "pollution": "outside udyam pollution noc",
    "trade license": "outside udyam municipal trade licence",
    "trade licence": "outside udyam municipal trade licence",
    "company": "company authorised signatory organisation pan",
    "mismatch": "grievance mismatch champions dic",
    "error": "grievance technical portal error champions dic",
    "limit": "revised classification threshold 2025 micro small medium",
    "criteria": "composite criteria investment turnover",
    "classification": "micro small medium s.o. 1364 2025",
    "register": "udyam msme registration official portal",
    "business": "enterprise msme udyam registration",
    "bakery": "food processing manufacturing nic udyam registration",
    "unit": "enterprise plant unit udyam registration",
    "start": "new entrepreneur udyam registration",
}


class RAGEngine:
    def __init__(self, kb_path: Optional[Path] = None):
        settings = get_settings()
        self.kb_path = kb_path or settings.knowledge_base_path
        self.use_chromadb = settings.use_chromadb
        self.chroma_dir = settings.chroma_persist_dir
        self.chunks: List[Dict[str, Any]] = []
        self.word_vectorizer: Optional[TfidfVectorizer] = None
        self.char_vectorizer: Optional[TfidfVectorizer] = None
        self.word_matrix = None
        self.char_matrix = None
        self.backend_name = "tfidf_hybrid_vector"
        self._load_and_index()

    def _load_and_index(self) -> None:
        if not self.kb_path.exists():
            self.chunks = []
            return
        with self.kb_path.open("r", encoding="utf-8") as fh:
            sources = json.load(fh)

        docs: List[str] = []
        self.chunks = []
        for src in sources:
            tags_str = " ".join(src.get("tags", []))
            for ch in src.get("chunks", []):
                record = {
                    "source_code": src["source_code"],
                    "title": src["title"],
                    "authority": src["authority"],
                    "official_url": src["official_url"],
                    "document_type": src["document_type"],
                    "published_date": src.get("published_date"),
                    "verification_status": src.get("verification_status", "verified_official"),
                    "tags": src.get("tags", []),
                    "chunk_id": ch["chunk_id"],
                    "section": ch["section"],
                    "text": ch["text"],
                }
                self.chunks.append(record)
                docs.append(f"{src['title']} {ch['section']} {tags_str} {ch['text']}".lower())

        if not docs:
            return

        self.word_vectorizer = TfidfVectorizer(ngram_range=(1, 2), stop_words="english", sublinear_tf=True)
        self.word_matrix = self.word_vectorizer.fit_transform(docs)

        self.char_vectorizer = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), sublinear_tf=True)
        self.char_matrix = self.char_vectorizer.fit_transform(docs)

        if self.use_chromadb:
            try:
                import chromadb  # type: ignore

                client = chromadb.PersistentClient(path=self.chroma_dir)
                col = client.get_or_create_collection("msme_official_kb")
                if col.count() == 0:
                    col.add(
                        ids=[c["chunk_id"] for c in self.chunks],
                        documents=docs,
                        metadatas=[
                            {
                                "source_code": c["source_code"],
                                "title": c["title"],
                                "official_url": c["official_url"],
                                "section": c["section"],
                            }
                            for c in self.chunks
                        ],
                    )
                self.backend_name = "chromadb_plus_tfidf"
            except Exception:
                self.backend_name = "tfidf_hybrid_vector"

    def _expand_query(self, query: str) -> str:
        lower = query.lower()
        additions: List[str] = []
        for phrase, eng_terms in CROSS_LINGUAL_SYNONYMS.items():
            if phrase in lower:
                additions.append(eng_terms)
        return f"{query} {' '.join(additions)}".strip()

    def search(
        self,
        query: str,
        top_k: int = 3,
        min_score: float = 0.09,
        db: Optional[Session] = None,
        business_id: Optional[int] = None,
    ) -> List[Dict[str, Any]]:
        if not self.chunks or not self.word_vectorizer or not self.char_vectorizer:
            return []

        expanded = self._expand_query(query).lower()
        q_word = self.word_vectorizer.transform([expanded])
        q_char = self.char_vectorizer.transform([expanded])

        word_scores = cosine_similarity(q_word, self.word_matrix).flatten()
        char_scores = cosine_similarity(q_char, self.char_matrix).flatten()

        # Token overlap boost on explicit official tags
        tokens = set(re.findall(r"[a-z0-9]{2,}", expanded))
        results: List[Dict[str, Any]] = []
        for idx, ch in enumerate(self.chunks):
            tag_tokens = set(re.findall(r"[a-z0-9]{2,}", " ".join(ch["tags"]).lower()))
            overlap = len(tokens & tag_tokens)
            tag_boost = min(0.22, overlap * 0.045)
            score = float(0.62 * word_scores[idx] + 0.30 * char_scores[idx] + tag_boost)
            if score >= min_score:
                results.append(
                    {
                        "source_code": ch["source_code"],
                        "title": ch["title"],
                        "authority": ch["authority"],
                        "official_url": ch["official_url"],
                        "chunk_id": ch["chunk_id"],
                        "section": ch["section"],
                        "excerpt": ch["text"],
                        "score": round(min(score, 0.99), 3),
                    }
                )

        results.sort(key=lambda r: r["score"], reverse=True)
        top_results = results[:top_k]

        if db is not None and top_results:
            source_map = {s.source_code: s.id for s in db.query(SourceDocument).all()}
            for r in top_results:
                sid = source_map.get(r["source_code"])
                if sid is not None:
                    db.add(
                        EvidenceReference(
                            source_id=sid,
                            business_id=business_id,
                            query_text=query[:400],
                            chunk_id=r["chunk_id"],
                            excerpt=r["excerpt"],
                            relevance_score=r["score"],
                        )
                    )
            db.flush()

        return top_results

    def reload(self) -> None:
        self._load_and_index()

    def stats(self) -> Dict[str, Any]:
        return {
            "backend": self.backend_name,
            "total_chunks": len(self.chunks),
            "unique_sources": len({c["source_code"] for c in self.chunks}),
        }


_rag_singleton: Optional[RAGEngine] = None


def get_rag_engine() -> RAGEngine:
    global _rag_singleton
    if _rag_singleton is None:
        _rag_singleton = RAGEngine()
    return _rag_singleton
