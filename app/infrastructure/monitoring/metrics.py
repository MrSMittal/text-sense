from prometheus_client import Counter, Histogram

TICKETS = Counter("tickets_total", "Processed tickets", ["intent", "action", "needs_human"])
TICKET_SECONDS = Histogram("ticket_seconds", "Processing time",
                           buckets=(0.5, 1, 2, 5, 10, 20, 40, 80))
LLM_CALLS = Counter("llm_calls_total", "LLM calls", ["model", "outcome"])
LLM_TOKENS = Counter("llm_tokens_total", "LLM tokens", ["model", "kind"])
FEEDBACK = Counter("feedback_total", "Feedback received", ["helpful"])