import hmac
from fastapi import Header, HTTPException
from app.core.config import settings

def require_api_key(x_api_key: str = Header(default="")):
    if not settings.api_key or not hmac.compare_digest(x_api_key.encode(), settings.api_key.encode()):
        raise HTTPException(401, "invalid API key")