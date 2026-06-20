"""Strings: character tables, string/pointer tables, records, font assets.

The canonical string key is
``{platform}.{game}.{table}.{record:04d}.{field}`` so a translation maps to an
exact byte location and TM/glossary can span platforms (plan §4).
"""

from __future__ import annotations

from django.db import models

from apps.catalog.models import Game


class CharTable(models.Model):
    """A ``.tbl`` byte-sequence -> glyph mapping for a game."""

    game = models.ForeignKey(Game, on_delete=models.CASCADE, related_name="char_tables")
    name = models.CharField(max_length=64)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["game", "name"], name="uq_chartable_game_name"),
        ]

    def __str__(self) -> str:
        return f"{self.game.title}:{self.name}"


class TblEntry(models.Model):
    class Type(models.TextChoices):
        GLYPH = "glyph", "Glyph"
        CONTROL = "control", "Control code"
        GAIJI = "gaiji", "Gaiji"

    char_table = models.ForeignKey(CharTable, on_delete=models.CASCADE, related_name="entries")
    byte_seq = models.BinaryField(help_text="Raw byte sequence.")
    glyph = models.CharField(max_length=32, blank=True)
    type = models.CharField(max_length=8, choices=Type.choices, default=Type.GLYPH)

    class Meta:
        verbose_name_plural = "tbl entries"

    def __str__(self) -> str:
        return f"{self.char_table}:{self.byte_seq.hex()}"


class StringTable(models.Model):
    game = models.ForeignKey(Game, on_delete=models.CASCADE, related_name="string_tables")
    name = models.CharField(max_length=64, help_text="officers, ports, commodities, ui, stat-labels, events…")
    base_offset = models.PositiveIntegerField(help_text="Headerless file offset of the first record.")
    record_size = models.PositiveIntegerField(default=0, help_text="0 for pointer-indexed (variable) tables.")
    count = models.PositiveIntegerField()
    pointer_indexed = models.BooleanField(default=False)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["game", "name"], name="uq_stringtable_game_name"),
        ]

    def __str__(self) -> str:
        return f"{self.game.title}:{self.name}"


class PointerTable(models.Model):
    class Endianness(models.TextChoices):
        LITTLE = "little", "Little-endian"
        BIG = "big", "Big-endian"

    string_table = models.OneToOneField(
        StringTable, on_delete=models.CASCADE, related_name="pointer_table", null=True, blank=True
    )
    base_offset = models.PositiveIntegerField()
    entry_size = models.PositiveSmallIntegerField(default=2)
    endianness = models.CharField(max_length=8, choices=Endianness.choices, default=Endianness.LITTLE)
    count = models.PositiveIntegerField()

    def __str__(self) -> str:
        return f"pointers@0x{self.base_offset:X} (x{self.count})"


class StringRecord(models.Model):
    string_table = models.ForeignKey(StringTable, on_delete=models.CASCADE, related_name="records")
    index = models.PositiveIntegerField()
    field = models.CharField(max_length=32, default="text")
    source_text = models.TextField(blank=True)
    key = models.CharField(
        max_length=255, unique=True, help_text="Canonical {platform}.{game}.{table}.{record:04d}.{field} key."
    )

    class Meta:
        ordering = ["string_table", "index"]
        constraints = [
            models.UniqueConstraint(
                fields=["string_table", "index", "field"], name="uq_record_table_index_field"
            ),
        ]

    def __str__(self) -> str:
        return self.key


class FontAsset(models.Model):
    game = models.ForeignKey(Game, on_delete=models.CASCADE, related_name="fonts")
    name = models.CharField(max_length=64)
    vram_location = models.PositiveIntegerField(null=True, blank=True)
    bpp = models.PositiveSmallIntegerField(default=2)
    is_vwf = models.BooleanField(default=False, help_text="Variable-width font.")
    tile_metadata = models.JSONField(default=dict, blank=True)

    def __str__(self) -> str:
        return f"{self.game.title}:{self.name}"
