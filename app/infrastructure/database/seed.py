"""Creates tables and loads the notebook's mock orders."""
import random
from datetime import timedelta
from app.core.config import settings
from app.infrastructure.database.session import Session, engine
from app.models.db import Base, Order

def make_orders(today, n=150):
    r = random.Random(7)
    for i in range(n):
        status = ["placed", "packed", "shipped", "delivered", "cancelled"][i % 5]
        method = "COD" if i % 3 == 0 else "UPI"
        amount = r.randint(5001, 9000) if i % 7 == 0 else r.randint(199, 4999)
        ago = [2, 7, 8, 15][(i // 5) % 4]
        refund = None
        if status == "cancelled" and method != "COD":
            refund = {"status": "processing", "amount": amount,
                      "date": str(today - timedelta(days=2))}
        moving = status in ("shipped", "delivered")
        yield Order(
            order_id=f"KRT-{100000 + i}", customer=r.choice(["Asha", "Ravi", "Meera"]),
            city=r.choice(["Pune", "Delhi", "Kochi"]),
            item=r.choice(["kettle", "shoes", "backpack"]), quantity=1,
            amount=amount, payment=method, status=status,
            ordered_on=today - timedelta(days=ago + 4),
            delivered_on=today - timedelta(days=ago) if status == "delivered" else None,
            courier="Delhivery" if moving else None,
            tracking_id=f"TRK{50000000 + i}" if moving else None,
            expected_on=today + timedelta(days=2) if status == "shipped" else None,
            refund=refund)

def seed():
    Base.metadata.create_all(engine)
    with Session.begin() as s:
        if not s.query(Order).first():
            s.add_all(make_orders(settings.today))

if __name__ == "__main__":
    seed()