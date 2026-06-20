"""Clyde web platform (Django project package).

Importing the Celery app here ensures the shared task queue is configured
whenever Django starts, matching the Weblate-style worker layout.
"""

from .celery import app as celery_app

__all__ = ["celery_app"]
