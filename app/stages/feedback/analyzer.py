from collections import defaultdict
from app.infrastructure.database import repository as repo

def summary() -> dict:
    by_intent = defaultdict(lambda: {"total": 0, "helpful": 0, "wrong_intent": 0})
    for row in repo.feedback_rows():
        s = by_intent[row["intent"] or "pending"]
        s["total"] += 1
        s["helpful"] += row["helpful"]
        s["wrong_intent"] += bool(row["correct_intent"] and row["correct_intent"] != row["intent"])
    return dict(by_intent)