"""Celery application for the Clyde worker (extract/insert/assemble/build)."""

from __future__ import annotations

import os

from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "clyde.settings")

app = Celery("clyde")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()


@app.task(bind=True, ignore_result=True)
def ping(self) -> str:
    """Trivial health-check task used by smoke tests."""
    return "pong"
