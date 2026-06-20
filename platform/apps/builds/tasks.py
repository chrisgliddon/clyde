"""Celery tasks for the extract/insert/build pipeline.

These are thin orchestration wrappers around the pure-Python ``romtools``
helpers so the heavy lifting stays unit-testable without a broker.
"""

from __future__ import annotations

from celery import shared_task

from romtools.roundtrip import StringTableDef, extract_strings, reinsert_strings
from romtools.tbl import load_tbl


@shared_task
def extract_table(rom_bytes: bytes, tbl_text: str, spec: dict) -> dict[str, str]:
    """Extract a fixed-cell string table to ``{key: text}``."""
    table = load_tbl(tbl_text)
    table_def = StringTableDef(table=table, **spec)
    return extract_strings(rom_bytes, table_def)


@shared_task
def reinsert_table(rom_bytes: bytes, tbl_text: str, spec: dict, translations: dict[str, str]) -> bytes:
    """Reinsert translations into a fixed-cell string table."""
    table = load_tbl(tbl_text)
    table_def = StringTableDef(table=table, **spec)
    return reinsert_strings(rom_bytes, table_def, translations)
