"""Background task dispatcher supporting Celery+Redis in production and inline execution in local dev."""
from typing import Callable

from celery import Celery

from app.config import settings

celery_app = Celery(
    "saksham_tasks",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
)
celery_app.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="Asia/Kolkata",
    enable_utc=True,
)


def dispatch_task(func: Callable, *args, **kwargs) -> None:
    """Dispatches via Celery when TASK_DISPATCH_MODE=celery, else runs safely inline."""
    if settings.task_dispatch_mode.lower() == "celery" and hasattr(func, "delay"):
        func.delay(*args, **kwargs)
    else:
        func(*args, **kwargs)
