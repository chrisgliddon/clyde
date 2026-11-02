"""Builds, reverse-engineering symbols, and task/bug tracking (plan §4).

ROMs are transient build inputs referenced by hash; only strings, RE
artifacts, and ``.bps`` patches are persisted.
"""

from __future__ import annotations

from django.db import models

from apps.catalog.models import Game


class ReSymbol(models.Model):
    class Kind(models.TextChoices):
        ROUTINE = "routine", "Routine"
        DATA = "data", "Data"
        TABLE = "table", "Table"
        VECTOR = "vector", "Vector"

    game = models.ForeignKey(Game, on_delete=models.CASCADE, related_name="re_symbols")
    address = models.PositiveIntegerField(help_text="SNES address.")
    name = models.CharField(max_length=128)
    kind = models.CharField(max_length=16, choices=Kind.choices, default=Kind.ROUTINE)
    notes = models.TextField(blank=True)
    decompiled_text = models.TextField(blank=True, help_text="PyGhidra decompiler output.")
    # An embedding column (pgvector) is added in a later phase for cross-game
    # routine matching; kept out of the MVP migration to avoid the extension dep.

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["game", "address", "name"], name="uq_resymbol_game_addr_name"),
        ]

    def __str__(self) -> str:
        return f"{self.name} @ ${self.address:06X}"


class Build(models.Model):
    class Status(models.TextChoices):
        QUEUED = "queued", "Queued"
        RUNNING = "running", "Running"
        SUCCESS = "success", "Success"
        FAILED = "failed", "Failed"

    game = models.ForeignKey(Game, on_delete=models.CASCADE, related_name="builds")
    input_rom_sha256 = models.CharField(max_length=64, blank=True)
    output_rom_sha256 = models.CharField(max_length=64, blank=True)
    commit = models.CharField(max_length=40, blank=True)
    bps_path = models.CharField(max_length=255, blank=True, help_text="Path to the distributable .bps patch.")
    status = models.CharField(max_length=8, choices=Status.choices, default=Status.QUEUED)
    log = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"build {self.pk} ({self.status})"


class Task(models.Model):
    class State(models.TextChoices):
        BACKLOG = "backlog", "Backlog"
        IN_PROGRESS = "in_progress", "In progress"
        BLOCKED = "blocked", "Blocked"
        DONE = "done", "Done"

    game = models.ForeignKey(Game, on_delete=models.CASCADE, related_name="tasks", null=True, blank=True)
    title = models.CharField(max_length=200)
    state = models.CharField(max_length=16, choices=State.choices, default=State.BACKLOG)
    detail = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return self.title


class Bug(models.Model):
    class Severity(models.TextChoices):
        LOW = "low", "Low"
        MEDIUM = "medium", "Medium"
        HIGH = "high", "High"

    game = models.ForeignKey(Game, on_delete=models.CASCADE, related_name="bugs", null=True, blank=True)
    build = models.ForeignKey(Build, on_delete=models.SET_NULL, related_name="bugs", null=True, blank=True)
    title = models.CharField(max_length=200)
    severity = models.CharField(max_length=8, choices=Severity.choices, default=Severity.MEDIUM)
    resolved = models.BooleanField(default=False)
    detail = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return self.title
