from app.core.config import settings
from app.infrastructure.database import repository as repo
from app.stages.agent.policies import POLICY

NOT_FOUND = {"ok": False, "error": "order not found"}

class OrderTools:
    """Tools bound to one customer, so nobody can act on another person's order."""

    def __init__(self, customer: str, intent: str):
        self.customer, self.intent = customer, intent
        self.registry = {f.__name__: f for f in [
            self.get_order, self.track_shipment, self.get_refund_status,
            self.get_policy, self.cancel_order, self.handoff_to_human]}

    def _load(self, order_id):
        return repo.get_order(order_id, self.customer, settings.today)

    def get_order(self, order_id):
        o = self._load(order_id)
        return {"ok": True, **o} if o else NOT_FOUND

    def track_shipment(self, order_id):
        o = self._load(order_id)
        keys = ["order_id", "status", "courier", "tracking_id", "expected_on", "delivered_on"]
        return {"ok": True, **{k: o[k] for k in keys}} if o else NOT_FOUND

    def get_refund_status(self, order_id):
        o = self._load(order_id)
        return {"ok": True, "order_id": order_id, "refund": o["refund"]} if o else NOT_FOUND

    def get_policy(self, topic):
        if topic not in POLICY:
            return {"ok": False, "error": f"valid topics: {list(POLICY)}"}
        return {"ok": True, "policy": POLICY[topic]}

    def cancel_order(self, order_id):
        if self.intent != "cancel_order":
            return {"ok": False, "error": "the customer did not ask to cancel"}
        return repo.cancel_order(order_id, self.customer, settings.today)

    def handoff_to_human(self, reason):
        return {"ok": True, "handoff": str(reason)}