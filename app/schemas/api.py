from pydantic import BaseModel, ConfigDict, Field

class TicketIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    ticket_id: str = Field(min_length=1, max_length=64)
    customer: str = Field(min_length=1, max_length=64)  # from your logged-in session
    text: str = Field(min_length=1, max_length=2000)

class TicketOut(BaseModel):
    request_id: str
    ticket_id: str
    status: str
    intent: str | None = None
    action: str | None = None
    reply: str | None = None
    needs_human: bool | None = None

class FeedbackIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    request_id: str
    helpful: bool
    correct_intent: str | None = Field(default=None, max_length=40)
    comment: str = Field(default="", max_length=500)