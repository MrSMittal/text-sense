from fastapi import APIRouter, Depends, HTTPException
from app.infrastructure.security.auth import require_api_key
from app.schemas.api import FeedbackIn
from app.stages.feedback import analyzer, collector

router = APIRouter(prefix="/feedback", dependencies=[Depends(require_api_key)])

@router.post("", status_code=201)
def submit(body: FeedbackIn):
    if not collector.collect(body):
        raise HTTPException(404, "unknown request_id")
    return {"ok": True}

@router.get("/summary")
def summary():
    return analyzer.summary()