from app.infrastructure.database import repository as repo
from app.schemas.agent import AgentResult
from app.stages.intent.classifier import parse_label
from app.stages.verification.verifier import gate
from app.core.config import settings

def test_parser_rejects_bad_labels():
    assert parse_label('{"intent":"fly","confidence":"high","summary":"x"}') is None
    assert parse_label("[1]") is None

def test_gate_blocks_invented_reply():
    res = gate(AgentResult(action="SHARE_STATUS", reply="KRT-999999 arrives soon."))
    assert res.action == "ESCALATE"

def test_cannot_cancel_someone_elses_order():
    out = repo.cancel_order("KRT-100001", "nobody", settings.today)
    assert out == {"ok": False, "error": "order not found"}