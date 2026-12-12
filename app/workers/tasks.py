from celery.signals import worker_ready
from prometheus_client import start_http_server
from app.core import pipeline
from app.infrastructure.llm.client import get_llm
from app.infrastructure.queue.celery_app import celery

@celery.task(name="process_ticket")
def process_ticket(request_id: str):
    pipeline.process(request_id, get_llm())

@worker_ready.connect
def serve_metrics(**_):
    start_http_server(9101)