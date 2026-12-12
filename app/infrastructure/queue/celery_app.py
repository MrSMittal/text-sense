from celery import Celery
from app.core.config import settings

celery = Celery("support", broker=settings.redis_url, include=["app.workers.tasks"])
celery.conf.update(task_acks_late=True, task_reject_on_worker_lost=True,
                   worker_prefetch_multiplier=1, task_ignore_result=True)