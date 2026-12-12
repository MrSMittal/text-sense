import time
from app.core.config import settings
from app.infrastructure.database import repository as repo
from app.infrastructure.monitoring.logging import jlog, log
from app.infrastructure.monitoring.metrics import TICKETS, TICKET_SECONDS
from app.stages.agent.orchestrator import escalate, run_agent
from app.stages.agent.policies import AGENT_INTENTS
from app.stages.agent.tools import OrderTools
from app.stages.intent.classifier import classify
from app.stages.verification.verifier import gate

def process(request_id: str, call) -> dict:
    ticket = repo.get_ticket(request_id)
    if ticket["status"] == "done":          # safe if the queue redelivers
        return ticket
    start, intent = time.time(), "OTHER"
    res = escalate("intent not automated")
    try:
        intent, source = classify(ticket["text"], call, settings.classifier_model)
        if source != "model":
            res = escalate(source)
        elif intent in AGENT_INTENTS:
            tools = OrderTools(ticket["customer"], intent)
            res = gate(run_agent(ticket["text"], intent, call, tools,
                                 settings.agent_model, settings.today))
    except Exception as e:
        log.exception("pipeline failed")
        res = escalate(f"fallback: {type(e).__name__}")
    ticket = repo.finish_ticket(request_id, intent=intent, action=res.action,
                                reply=res.reply, needs_human=res.needs_human,
                                decided_by=res.decided_by)
    TICKETS.labels(intent, res.action, str(res.needs_human)).inc()
    TICKET_SECONDS.observe(time.time() - start)
    jlog("ticket_done", request_id=request_id, intent=intent, action=res.action,
         needs_human=res.needs_human, decided_by=res.decided_by)
    return ticket