from __future__ import annotations

from django.apps import AppConfig


class StringsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.strings"
    label = "strings"
    verbose_name = "Strings (tables, records, pointers, fonts)"
