import json
from pydantic import ValidationError
from app.stages.intent.schemas import TicketLabel

PROMPT = """Role: You label messages for the Kartly order desk.
Content: choose exactly one intent.
track_order: where an order is
cancel_order: cancel an order
get_refund: wants money back
track_refund: status of a refund
delivery_period: how long delivery takes
delivery_options: available shipping methods
change_order: change items in an order
change_shipping_address: change the delivery address
check_refund_policy: rules for refunds
check_cancellation_fee: cost of cancelling
payment_issue: a payment failed or went wrong
get_invoice: wants to receive an invoice
OTHER: anything else
Output: JSON only: {"intent": "...", "confidence": "high" or "low",
"summary": "under 15 words"}"""

def parse_label(raw):
    try:
        data = json.loads(raw)
        if not isinstance(data, dict):
            return None
        data.pop("reasoning", None)
        return TicketLabel.model_validate(data)
    except (json.JSONDecodeError, TypeError, ValidationError):
        return None

def classify(text, call, model) -> tuple[str, str]:
    """Returns (intent, source). source is 'model' or the fallback reason."""
    try:
        reply = call([{"role": "system", "content": PROMPT},
                      {"role": "user", "content": text}], model)
    except Exception as e:
        return "OTHER", f"fallback: {type(e).__name__}"
    label = parse_label(reply["content"])
    return (label.intent, "model") if label else ("OTHER", "fallback: invalid reply")