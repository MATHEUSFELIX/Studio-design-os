"""Celery worker configuration. Used when running via docker-compose."""
from celery import Celery
from app.config import get_settings

settings = get_settings()

celery_app = Celery(
    "creative_commerce",
    broker=settings.rabbitmq_url,
    backend=settings.redis_url,
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_routes={
        "app.tasks.render_task.*": {"queue": "render_queue"},
        "app.tasks.scoring_task.*": {"queue": "scoring_queue"},
        "app.tasks.training_task.*": {"queue": "training_queue"},
    },
)
