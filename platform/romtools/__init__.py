"""Clyde ROM tools — pure-Python helpers for SFC/SNES ROM surgery.

These modules carry no Django dependency so they can be unit-tested in
isolation and reused from Celery workers. They cover the I/O-trivial work
described in the technical plan: ``.tbl`` codecs, LoROM/HiROM address math,
pointer tables, header checksums, and a string extract/reinsert round-trip.
"""

from .addressing import MapMode, pc_to_snes, snes_to_pc
from .checksum import compute_checksum, fix_checksum
from .pointers import read_pointers, write_pointers
from .roundtrip import StringTableDef, extract_strings, reinsert_strings
from .tbl import Table, load_tbl

__all__ = [
    "MapMode",
    "Table",
    "StringTableDef",
    "compute_checksum",
    "extract_strings",
    "fix_checksum",
    "load_tbl",
    "pc_to_snes",
    "read_pointers",
    "reinsert_strings",
    "snes_to_pc",
    "write_pointers",
]
