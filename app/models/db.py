from datetime import date, datetime, timezone
from sqlalchemy import JSON, ForeignKey, String, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

def now():
    return datetime.now(timezone.utc)

class Base(DeclarativeBase):
    pass

class Order(Base):
    __tablename__ = "orders"
    order_id: Mapped[str] = mapped_column(String(16), primary_key=True)
    customer: Mapped[str] = mapped_column(String(64))
    city: Mapped[str] = mapped_column(String(64))
    item: Mapped[str] = mapped_column(String(64))
    quantity: Mapped[int]
    amount: Mapped[int]
    payment: Mapped[str] = mapped_column(String(8))
    status: Mapped[str] = mapped_column(String(16))
    ordered_on: Mapped[date]
    delivered_on: Mapped[date | None]
    courier: Mapped[str | None] = mapped_column(String(32))
    tracking_id: Mapped[str | None] = mapped_column(String(32))
    expected_on: Mapped[date | None]
    refund: Mapped[dict | None] = mapped_column(JSON)

class Ticket(Base):
    __tablename__ = "tickets"
    request_id: Mapped[str] = mapped_column(String(32), primary_key=True)
    ticket_id: Mapped[str] = mapped_column(String(64))
    customer: Mapped[str] = mapped_column(String(64))
    text: Mapped[str] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(16), default="queued")
    intent: Mapped[str | None] = mapped_column(String(40))
    action: Mapped[str | None] = mapped_column(String(40))
    reply: Mapped[str | None] = mapped_column(Text)
    needs_human: Mapped[bool | None]
    decided_by: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(default=now)

class Feedback(Base):
    __tablename__ = "feedback"
    id: Mapped[int] = mapped_column(primary_key=True)
    request_id: Mapped[str] = mapped_column(ForeignKey("tickets.request_id"))
    helpful: Mapped[bool]
    correct_intent: Mapped[str | None] = mapped_column(String(40))
    comment: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(default=now)