import os
from datetime import date
from dotenv import load_dotenv

load_dotenv()

class Settings:
    groq_api_key = os.getenv("GROQ_API_KEY", "")
    llm_url = os.getenv("LLM_URL", "https://api.groq.com/openai/v1")
    classifier_model = os.getenv("CLASSIFIER_MODEL", "openai/gpt-oss-120b")
    agent_model = os.getenv("AGENT_MODEL", "openai/gpt-oss-120b")
    requests_per_minute = int(os.getenv("LLM_RPM", "30"))
    database_url = os.getenv("DATABASE_URL", "sqlite:///./support.db")
    redis_url = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    api_key = os.getenv("API_KEY", "")

    @property
    def today(self) -> date:
        fixed = os.getenv("TODAY")
        return date.fromisoformat(fixed) if fixed else date.today()

settings = Settings()