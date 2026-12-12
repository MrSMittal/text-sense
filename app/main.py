import uuid
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from prometheus_client import make_asgi_app
from app.api.routes import feedback, status, support
from app.infrastructure.llm.client import get_llm
from app.infrastructure.monitoring.logging import jlog

def create_app(call=None):
    app = FastAPI(title="Kartly Support AI")
    app.state.call = call or get_llm()

    @app.exception_handler(RequestValidationError)
    async def rejected(request: Request, exc: RequestValidationError):
        rid = uuid.uuid4().hex
        jlog("ticket_rejected", request_id=rid)
        return JSONResponse({"request_id": rid, "detail": "invalid request"},
                            status_code=422, headers={"X-Request-ID": rid})

    for module in (support, status, feedback):
        app.include_router(module.router)
    app.mount("/metrics", make_asgi_app())
    return app

app = create_app()  