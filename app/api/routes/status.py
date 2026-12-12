from fastapi import APIRouter, Depends, HTTPException
from app.infrastructure.database import repository as repo
from app.infrastructure.security.auth import require_api_key
from app.schemas.api import TicketOut

router = APIRouter()

@router.get("/healthz")
def healthz():
    return {"status": "ok"}

@router.get("/tickets/{request_id}", response_model=TicketOut,
            dependencies=[Depends(require_api_key)])
def ticket_status(request_id: str):
    ticket = repo.get_ticket(request_id)
    if not ticket:
        raise HTTPException(404, "not found")
    return ticket