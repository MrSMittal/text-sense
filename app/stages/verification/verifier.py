from app.stages.agent.orchestrator import escalate
from app.stages.agent.policies import returnable
from app.stages.verification import rules as r

def cancel_ran(res):
    return any(s["action"] == "cancel_order" and s["observation"].get("ok") for s in res.steps)

def verify(res):
    if res.action in ("ESCALATE", "ASK_ORDER_ID"):
        return []
    facts = [p for s in res.steps for p in r.walk(s["observation"])]
    text = " ".join(str(v) for _, v in facts)
    amounts = {float(v) for k, v in facts if k == "amount"}
    problems = [f"unverified {x}" for rx in (r.ORDER_RE, r.TRACK_RE, r.DATE_RE)
                for x in rx.findall(res.reply) if x not in text]
    problems += [f"unverified amount {a}" for a in r.money(res.reply) if a not in amounts]
    if r.BAD_DATE_RE.search(res.reply) or "{" in res.reply or "[" in res.reply:
        problems.append("unchecked date format or placeholder")
    if not res.reply or len(res.reply.split()) > 60:
        problems.append("bad reply length")
    order = next((s["observation"] for s in res.steps
                  if s["action"] == "get_order" and s["observation"].get("ok")), None)
    if not order:
        return problems + ["no order record"]
    if res.action == "CANCEL_ORDER" and not cancel_ran(res):
        problems.append("cancel never ran")
    if r.CANCEL_CLAIM_RE.search(res.reply) and not (cancel_ran(res) or order["status"] == "cancelled"):
        problems.append("false cancellation claim")
    if res.action == "OFFER_RETURN" and not returnable(order):
        problems.append("return not allowed")
    if res.action == "SHARE_REFUND_STATUS" and not order["refund"]:
        problems.append("no refund record")
    return problems

def gate(res):
    problems = verify(res)
    if not problems:
        return res
    note = " (ORDER ALREADY CANCELLED)" if cancel_ran(res) else ""
    return escalate(f"fallback: verify: {problems[0]}{note}", res.steps, res.order_id)