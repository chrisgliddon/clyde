from __future__ import annotations

from django.apps import AppConfig


class BuildsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.builds"
    label = "builds"
    verbose_name = "Builds, RE symbols, tasks, bugs"
