from __future__ import annotations

from django.contrib import admin

from .models import Game, Platform, Project

admin.site.register(Platform)
admin.site.register(Game)
admin.site.register(Project)
