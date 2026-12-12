import json
from openai import BadRequestError
from app.schemas.agent import AgentResult
from app.stages.agent.policies import ACTIONS, HOLDING_REPLY
from app.stages.verification.rules import ORDER_RE, clean

RULES = """Role: Kartly order-desk agent. TODAY is __TODAY__.
Content: tools and arguments:
get_order(order_id), track_shipment(order_id), get_refund_status(order_id),
get_policy(topic: cancel|return|refund), cancel_order(order_id), handoff_to_human(reason)
Final actions: SHARE_STATUS, CANCEL_ORDER, OFFER_RETURN, SHARE_REFUND_STATUS, ASK_ORDER_ID, ESCALATE.
Procedure: always call get_order first. If not found, ESCALATE. Then by intent:
track_order: SHARE_STATUS.
cancel_order: if already cancelled, SHARE_STATUS. If placed or packed, and (COD or amount <= 5000), call cancel_order then CANCEL_ORDER. If delivered, days_since_delivery <= 7 and amount <= 5000, OFFER_RETURN. Otherwise ESCALATE.
get_refund: if a refund record exists, SHARE_REFUND_STATUS. If delivered, days_since_delivery <= 7 and amount <= 5000, OFFER_RETURN. Otherwise ESCALATE.
track_refund: if a refund record exists, SHARE_REFUND_STATUS. Otherwise ESCALATE.
Reply: at most 60 words, only facts from observations, dates as YYYY-MM-DD, money as ₹ amounts.
Output: one JSON object only, either
{"action": "tool_name", "arguments": {...}}
or {"final": {"action": "FINAL_ACTION", "reply": "..."}}"""

def escalate(why, steps=None, oid=None):
    return AgentResult(action="ESCALATE", reply=HOLDING_REPLY, steps=steps or [],
                       needs_human=True, decided_by=why, order_id=oid)

def run_agent(text, intent, call, tools, model, today, max_steps=6):
    ids = set(ORDER_RE.findall(clean(text).upper()))
    if not ids:
        return AgentResult(action="ASK_ORDER_ID", decided_by="no order id",
                           reply="Please share your order ID (it starts with KRT-).")
    if len(ids) > 1:
        return escalate("several order ids")
    oid = ids.pop()
    messages = [{"role": "system", "content": RULES.replace("__TODAY__", str(today))},
                {"role": "user", "content": f"Intent: {intent}\nMessage: {text}"}]
    steps = []
    for _ in range(max_steps):
        try:
            content = call(messages, model)["content"]
            step = json.loads(content)
            messages.append({"role": "assistant", "content": content})
        except (BadRequestError, json.JSONDecodeError, TypeError):
            messages.append({"role": "user", "content": "Observation: reply with valid JSON only."})
            continue
        except Exception as e:
            return escalate(f"fallback: {type(e).__name__}", steps, oid)

        if not isinstance(step, dict):
            obs = {"error": "reply must be a JSON object"}
        elif "final" in step:
            f = step["final"]
            if not any(s["action"] == "get_order" for s in steps):
                obs = {"error": "call get_order first"}
            elif not isinstance(f, dict) or f.get("action") not in ACTIONS:
                obs = {"error": f"final action must be one of {sorted(ACTIONS)}"}
            elif f["action"] == "ESCALATE":
                return escalate("agent chose to escalate", steps, oid)
            else:
                return AgentResult(action=f["action"], reply=clean(f.get("reply", "")),
                                   steps=steps, order_id=oid)
        else:
            name, args = step.get("action"), step.get("arguments", {})
            if not isinstance(name, str) or name not in tools.registry:
                obs = {"error": f"unknown tool; use {list(tools.registry)}"}
            elif not isinstance(args, dict) or args.get("order_id", oid) != oid:
                obs = {"error": "bad arguments, or a different order id"}
            else:
                try:
                    obs = tools.registry[name](**args)
                except (TypeError, ValueError) as e:
                    obs = {"error": f"bad arguments: {e}"}
                steps.append({"action": name, "observation": obs})
        messages.append({"role": "user", "content": "Observation: " + json.dumps(obs)})
    return escalate("fallback: step limit", steps, oid)