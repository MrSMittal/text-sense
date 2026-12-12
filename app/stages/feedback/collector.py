from app.infrastructure.database import repository as repo
from app.infrastructure.monitoring.metrics import FEEDBACK
from app.schemas.api import FeedbackIn

def collect(body: FeedbackIn) -> bool:
    if not repo.get_ticket(body.request_id):
        return False
    repo.add_feedback(**body.model_dump())
    FEEDBACK.labels(str(body.helpful)).inc()
    return True