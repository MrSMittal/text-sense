import random, time
from functools import lru_cache
from openai import OpenAI, APIConnectionError, InternalServerError, RateLimitError
from app.core.config import settings
from app.infrastructure.llm.rate_limiter import RateLimiter
from app.infrastructure.monitoring.metrics import LLM_CALLS, LLM_TOKENS

RETRYABLE = (RateLimitError, APIConnectionError, InternalServerError)

class LLMClient:
    def __init__(self, attempts=4):
        self.sdk = OpenAI(api_key=settings.groq_api_key, base_url=settings.llm_url,
                          max_retries=0, timeout=30)
        self.limiter = RateLimiter(settings.requests_per_minute)
        self.attempts = attempts

    def __call__(self, messages, model):
        for attempt in range(1, self.attempts + 1):
            self.limiter.acquire()
            try:
                r = self.sdk.chat.completions.create(
                    model=model, messages=messages, temperature=0,
                    reasoning_effort="low", max_completion_tokens=1000,
                    response_format={"type": "json_object"})
                LLM_CALLS.labels(model, "ok").inc()
                LLM_TOKENS.labels(model, "in").inc(r.usage.prompt_tokens)
                LLM_TOKENS.labels(model, "out").inc(r.usage.completion_tokens)
                return {"content": r.choices[0].message.content}
            except RETRYABLE as e:
                LLM_CALLS.labels(model, type(e).__name__).inc()
                if attempt == self.attempts:
                    raise
                resp = getattr(e, "response", None)
                wait = resp.headers.get("retry-after") if resp is not None else None
                time.sleep(min(20, float(wait) if wait else 2 ** attempt) + random.random())

@lru_cache
def get_llm():
    return LLMClient()