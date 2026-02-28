from celery import Celery
from app.core.config import settings

celery_app = Celery(
    "trading_worker",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL,
)

celery_app.conf.task_routes = {"app.worker.tasks.*": "main-queue"}

# Import tasks to register them
import app.worker.tasks

