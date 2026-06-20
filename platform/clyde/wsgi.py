"""WSGI entrypoint (gunicorn target for clyde-web)."""

from __future__ import annotations

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "clyde.settings")

application = get_wsgi_application()
