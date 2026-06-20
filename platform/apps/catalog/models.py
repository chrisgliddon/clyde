"""Catalog: platforms, games, and their 1:1 Weblate projects.

Titles are modelled across platforms so translation memory and glossary
reuse can span every release of a series (plan §4, §6).
"""

from __future__ import annotations

from django.db import models


class Platform(models.Model):
    class Family(models.TextChoices):
        CONSOLE = "console", "Console / handheld"
        COMPUTER = "computer", "Home computer"

    name = models.CharField(max_length=64, unique=True)
    family = models.CharField(max_length=16, choices=Family.choices)
    maker = models.CharField(max_length=64, blank=True)
    release_regions = models.CharField(max_length=128, blank=True)

    class Meta:
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name


class Game(models.Model):
    class EngineType(models.TextChoices):
        BYTECODE_VM = "bytecode_vm", "Bytecode VM"
        NATIVE_65816 = "native_65816", "Native 65816"

    class MapMode(models.TextChoices):
        LOROM = "lorom", "LoROM"
        HIROM = "hirom", "HiROM"
        EXHIROM = "exhirom", "ExHiROM"

    title = models.CharField(max_length=128)
    alt_titles = models.TextField(blank=True, help_text="Newline-separated alternate titles.")
    platform = models.ForeignKey(Platform, on_delete=models.PROTECT, related_name="games")
    region = models.CharField(max_length=32, blank=True)
    engine_type = models.CharField(max_length=16, choices=EngineType.choices)
    map_mode = models.CharField(max_length=8, choices=MapMode.choices, default=MapMode.LOROM)
    header_present = models.BooleanField(
        default=False, help_text="True if the dump has a 512-byte SMC header."
    )
    rom_sha256 = models.CharField(
        max_length=64, blank=True, help_text="Hash of the canonical headerless ROM."
    )

    class Meta:
        ordering = ["title"]
        constraints = [
            models.UniqueConstraint(
                fields=["title", "platform", "region"], name="uq_game_title_platform_region"
            ),
        ]

    def __str__(self) -> str:
        return f"{self.title} ({self.platform})"


class Project(models.Model):
    """1:1 with a Weblate project; integration is REST-only, never shared tables."""

    game = models.OneToOneField(Game, on_delete=models.CASCADE, related_name="project")
    weblate_project_slug = models.SlugField(max_length=128, unique=True)
    source_language = models.CharField(max_length=16, default="ja")
    target_languages = models.CharField(
        max_length=128, default="en", help_text="Comma-separated language codes."
    )

    def __str__(self) -> str:
        return self.weblate_project_slug
