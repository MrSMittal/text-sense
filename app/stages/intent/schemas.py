from typing import Literal
from pydantic import BaseModel, ConfigDict, Field

IN_SCOPE = ["track_order", "cancel_order", "get_refund", "track_refund",
            "delivery_period", "delivery_options", "change_order",
            "change_shipping_address", "check_refund_policy",
            "check_cancellation_fee", "payment_issue", "get_invoice"]
LABELS = IN_SCOPE + ["OTHER"]

class TicketLabel(BaseModel):
    model_config = ConfigDict(extra="forbid")
    intent: Literal[tuple(LABELS)]
    confidence: Literal["high", "low"]
    summary: str = Field(max_length=120)