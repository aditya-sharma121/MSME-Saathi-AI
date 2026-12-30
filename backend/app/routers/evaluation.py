"""Testing & Evaluation Dashboard router."""
from __future__ import annotations

from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import ConversationMessage, EvaluationRun, User
from ..schemas import EvaluationRunOut
from ..security import get_current_user
from ..services.evaluation_suite import SCENARIOS, run_evaluation_suite

router = APIRouter(prefix="/evaluation", tags=["Testing & Evaluation"])


@router.get("/scenarios", response_model=dict)
def list_scenarios():
    return {"total": len(SCENARIOS), "scenarios": SCENARIOS}


@router.post("/run", response_model=EvaluationRunOut)
def trigger_evaluation_run(
    _current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return run_evaluation_suite(db, persist=True)


@router.get("/runs", response_model=List[EvaluationRunOut])
def list_evaluation_runs(
    _current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return db.query(EvaluationRun).order_by(EvaluationRun.id.desc()).limit(10).all()


@router.get("/telemetry", response_model=dict)
def live_telemetry(
    _current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    msgs = db.query(ConversationMessage).filter_by(role="assistant").all()
    latencies = [m.latency_ms for m in msgs if m.latency_ms is not None]
    total_tokens = sum(m.estimated_tokens or 0 for m in msgs)
    total_cost = sum(m.estimated_cost_usd or 0.0 for m in msgs)
    uncertain = sum(1 for m in msgs if m.uncertainty_flag)
    return {
        "assistant_turns": len(msgs),
        "avg_latency_ms": round(sum(latencies) / max(1, len(latencies)), 2) if latencies else 0.0,
        "total_estimated_tokens": total_tokens,
        "total_estimated_cost_usd": round(total_cost, 6),
        "uncertainty_warnings_issued": uncertain,
    }
