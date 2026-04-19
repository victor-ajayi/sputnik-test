from celery import Celery

from src.config import get_settings

settings = get_settings()

celery_app = Celery(
    "file_tasks",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
)

celery_app.conf.update(
    task_acks_late=True,
    worker_prefetch_multiplier=1,
)
