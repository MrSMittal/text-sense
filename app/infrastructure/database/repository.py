from datetime import date
from sqlalchemy import select
from app.infrastructure.database.session import Session
from app.models.db import Feedback, Order, Ticket
from app.stages.agent.policies import LIMIT

def as_dict(row):
    out = {c.name: getattr(row, c.name) for c in row.__table__.columns}
    return {k: v.isoformat() if isinstance(v, date) else v for k, v in out.items()}

def _owned(s, order_id, customer, lock=False):
    o = s.get(Order, order_id, with_for_update=lock)
    return o if o and o.customer == customer else None

def get_order(order_id, customer, today):
    with Session() as s:
        o = _owned(s, order_id, customer)
        if not o:
            return None
        out = as_dict(o)
        if o.delivered_on:
            out["days_since_delivery"] = (today - o.delivered_on).days
        return out

def cancel_order(order_id, customer, today):
    with Session.begin() as s:
        o = _owned(s, order_id, customer, lock=True)   # row lock on Postgres
        if not o:
            return {"ok": False, "error": "order not found"}
        if o.status not in ("placed", "packed"):
            return {"ok": False, "error": f"cannot cancel a {o.status} order"}
        if o.payment != "COD" and o.amount > LIMIT:
            return {"ok": False, "error": "refund above limit, escalate"}
        o.status = "cancelled"
        if o.payment != "COD":
            o.refund = {"status": "initiated", "amount": o.amount, "date": str(today)}
        return {"ok": True, "order_id": order_id, "status": "cancelled", "refund": o.refund}

def create_ticket(**fields):
    with Session.begin() as s:
        s.add(Ticket(**fields))

def get_ticket(request_id):
    with Session() as s:
        t = s.get(Ticket, request_id)
        return as_dict(t) if t else None

def finish_ticket(request_id, **fields):
    with Session.begin() as s:
        t = s.get(Ticket, request_id)
        for k, v in fields.items():
            setattr(t, k, v)
        t.status = "done"
    return get_ticket(request_id)

def add_feedback(**fields):
    with Session.begin() as s:
        s.add(Feedback(**fields))

def feedback_rows():
    query = select(Ticket.intent, Feedback.helpful, Feedback.correct_intent).join(
        Ticket, Ticket.request_id == Feedback.request_id)
    with Session() as s:
        return [dict(row._mapping) for row in s.execute(query)]