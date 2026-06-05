"""Celery application configured against Redis broker/result backend."""
from __future__ import annotations

from celery import Celery

from app.core.config import settings

celery_app = Celery(
    "solar",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL,
)
celery_app.conf.update(task_track_started=True, task_time_limit=300)
