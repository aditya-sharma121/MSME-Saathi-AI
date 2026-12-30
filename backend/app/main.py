"""FastAPI entry point for MSME Saathi AI."""
from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import get_settings
from .database import Base, SessionLocal, engine
from .routers import application, assistant, auth, business, checklist, evaluation, knowledge
from .services.rag_engine import get_rag_engine
from .services.seed import seed_database

settings = get_settings()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    settings.validate_production_security()
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_database(db)
    finally:
        db.close()
    # Warm up RAG index
    get_rag_engine()
    yield


app = FastAPI(
    title="MSME Saathi AI API",
    description=(
        "Voice-First Business Registration & Compliance Navigator for Indian MSMEs "
        "(EY Techathon 7 — Mission: AI for Every Business). "
        "Note: Candidate journey Udyam Registration is marked PROVISIONAL pending organiser confirmation. "
        "Mock applications are NEVER officially submitted."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

API_PREFIX = "/api/v1"
app.include_router(auth.router, prefix=API_PREFIX)
app.include_router(business.router, prefix=API_PREFIX)
app.include_router(assistant.router, prefix=API_PREFIX)
app.include_router(knowledge.router, prefix=API_PREFIX)
app.include_router(checklist.router, prefix=API_PREFIX)
app.include_router(application.router, prefix=API_PREFIX)
app.include_router(evaluation.router, prefix=API_PREFIX)


@app.get("/")
def root():
    return {
        "service": settings.app_name,
        "status": "ok",
        "journey_status": "PROVISIONAL (Udyam Registration)",
        "provider_mode": settings.effective_provider,
        "is_simulated_ai": settings.effective_provider == "demo",
        "docs_url": "/docs",
    }


@app.get("/api/v1/health")
def health():
    rag = get_rag_engine()
    return {
        "status": "healthy",
        "database_backend": "sqlite" if settings.database_url.startswith("sqlite") else "postgresql",
        "provider_mode": settings.effective_provider,
        "is_simulated_ai": settings.effective_provider == "demo",
        "rag": rag.stats(),
    }
