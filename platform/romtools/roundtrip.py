"""Fixed-cell string table extract/reinsert.

Koei name/stat tables are fixed-width cells, not free script, so the MVP
extractor/inserter handles fixed-record tables. Each record is
``record_size`` bytes: the encoded text, an optional terminator byte, then
fill bytes. With ``translation == source`` the reinserted ROM is
byte-identical to the input — the invariant the CI round-trip test asserts.
"""

from __future__ import annotations

from dataclasses import dataclass

from .tbl import Table


@dataclass
class StringTableDef:
    name: str
    base: int
    record_size: int
    count: int
    table: Table
    field: str = "text"
    terminator: int | None = None
    fill: int = 0x00
    key_prefix: str | None = None

    def key(self, index: int) -> str:
        prefix = self.key_prefix or self.name
        return f"{prefix}.{index:04d}.{self.field}"

    def _record_bounds(self, index: int) -> tuple[int, int]:
        start = self.base + index * self.record_size
        return start, start + self.record_size


def extract_strings(rom: bytes, table_def: StringTableDef) -> dict[str, str]:
    end = table_def.base + table_def.count * table_def.record_size
    if end > len(rom):
        raise ValueError("string table extends past end of ROM")
    out: dict[str, str] = {}
    for i in range(table_def.count):
        start, stop = table_def._record_bounds(i)
        cell = rom[start:stop]
        if table_def.terminator is not None and table_def.terminator in cell:
            cell = cell[: cell.index(table_def.terminator)]
        out[table_def.key(i)] = table_def.table.decode(cell)
    return out


def reinsert_strings(
    rom: bytes,
    table_def: StringTableDef,
    translations: dict[str, str],
) -> bytes:
    end = table_def.base + table_def.count * table_def.record_size
    if end > len(rom):
        raise ValueError("string table extends past end of ROM")
    out = bytearray(rom)
    for i in range(table_def.count):
        key = table_def.key(i)
        if key not in translations:
            continue
        encoded = table_def.table.encode(translations[key])
        budget = table_def.record_size
        if table_def.terminator is not None and len(encoded) < budget:
            encoded = encoded + bytes([table_def.terminator])
        if len(encoded) > budget:
            raise ValueError(f"{key}: encoded {len(encoded)} bytes exceeds record size {budget}")
        cell = encoded + bytes([table_def.fill]) * (budget - len(encoded))
        start, stop = table_def._record_bounds(i)
        out[start:stop] = cell
    return bytes(out)
