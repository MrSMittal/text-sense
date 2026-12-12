import uuid
from fastapi import APIRouter, Depends, HTTPException, Request, Response
from app.core import pipeline
from app.infrastructure.database import repository as repo
from app.infrastructure.security.auth import require_api_key
from app.schemas.api import TicketIn, TicketOut
from app.workers.tasks import process_ticket

router = APIRouter(dependencies=[Depends(require_api_key)])

def new_ticket(body: TicketIn, response: Response) -> str:
    rid = uuid.uuid4().hex
    repo.create_ticket(request_id=rid, **body.model_dump())
    response.headers["X-Request-ID"] = rid
    return rid

@router.post("/tickets", response_model=TicketOut)
def create(body: TicketIn, request: Request, response: Response):
    return pipeline.process(new_ticket(body, response), request.app.state.call)

@router.post("/tickets/async", response_model=TicketOut, status_code=202)
def create_async(body: TicketIn, response: Response):
    rid = new_ticket(body, response)
    try:
        process_ticket.delay(rid)
    except Exception:
        raise HTTPException(503, "queue unavailable")
    return repo.get_ticket(rid)