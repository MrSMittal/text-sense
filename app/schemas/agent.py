from pydantic import BaseModel, Field

class AgentResult(BaseModel):
    action: str
    reply: str
    steps: list = Field(default_factory=list)
    needs_human: bool = False
    decided_by: str = "agent"
    order_id: str | None = None