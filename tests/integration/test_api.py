import json
from fastapi.testclient import TestClient
from app.core.config import settings
from app.infrastructure.database.session import Session
from app.main import create_app
from app.models.db import Order

OID = "KRT-100002"   # a shipped order
HEADERS = {"X-API-Key": "test-key"}

def scripted(messages, model):
    if "label messages" in messages[0]["content"]:
        out = {"intent": "track_order", "confidence": "high", "summary": "where"}
    elif len(messages) == 2:
        out = {"action": "get_order", "arguments": {"order_id": OID}}
    else:
        out = {"final": {"action": "SHARE_STATUS", "reply": f"Order {OID} is shipped."}}
    return {"content": json.dumps(out)}

def broken(messages, model):
    raise RuntimeError("model down")

def post(call):
    with Session() as s:
        customer = s.get(Order, OID).customer
    body = {"ticket_id": "T1", "customer": customer, "text": f"Where is my order {OID}?"}
    return TestClient(create_app(call)).post("/tickets", json=body, headers=HEADERS)

def test_happy_path():
    assert post(scripted).json()["action"] == "SHARE_STATUS"

def test_model_down_goes_to_human():
    r = post(broken)
    assert r.status_code == 200 and r.json()["needs_human"]

def test_bad_input():
    r = TestClient(create_app(broken)).post("/tickets", json={}, headers=HEADERS)
    assert r.status_code == 422

def test_auth_required():
    assert TestClient(create_app(broken)).get("/feedback/summary").status_code == 401