LIMIT = 5000
RETURN_DAYS = 7
HOLDING_REPLY = "Thanks for your message. A colleague will get back to you within 24 hours."
AGENT_INTENTS = {"track_order", "cancel_order", "get_refund", "track_refund"}
ACTIONS = {"SHARE_STATUS", "CANCEL_ORDER", "OFFER_RETURN",
           "SHARE_REFUND_STATUS", "ASK_ORDER_ID", "ESCALATE"}
POLICY = {
    "cancel": "Only placed or packed orders can be cancelled. Prepaid orders above 5000 need a human.",
    "return": "Delivered orders can be returned within 7 days. Above 5000 needs a human.",
    "refund": "Cancelled prepaid orders are refunded. COD orders cancelled before delivery need no refund.",
}

def returnable(order: dict) -> bool:
    return (order["status"] == "delivered" and order["amount"] <= LIMIT
            and order["days_since_delivery"] <= RETURN_DAYS)