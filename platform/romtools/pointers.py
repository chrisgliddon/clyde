"""Read/write SNES pointer tables.

A pointer table is ``count`` entries of ``entry_size`` bytes (2 or 3),
little- or big-endian, holding SNES addresses. ``read_pointers`` returns the
raw stored values; convert them to file offsets with
:func:`romtools.addressing.snes_to_pc` and the appropriate map mode.
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import Literal

Endianness = Literal["little", "big"]


def read_pointers(
    rom: bytes,
    base: int,
    count: int,
    entry_size: int = 2,
    endianness: Endianness = "little",
) -> list[int]:
    if entry_size not in (2, 3):
        raise ValueError("entry_size must be 2 or 3")
    if base < 0 or count < 0:
        raise ValueError("base and count must be non-negative")
    end = base + count * entry_size
    if end > len(rom):
        raise ValueError("pointer table extends past end of ROM")
    out: list[int] = []
    for i in range(count):
        start = base + i * entry_size
        out.append(int.from_bytes(rom[start : start + entry_size], endianness))
    return out


def write_pointers(
    rom: bytes,
    base: int,
    values: Sequence[int],
    entry_size: int = 2,
    endianness: Endianness = "little",
) -> bytes:
    if entry_size not in (2, 3):
        raise ValueError("entry_size must be 2 or 3")
    end = base + len(values) * entry_size
    if end > len(rom):
        raise ValueError("pointer table extends past end of ROM")
    limit = 1 << (entry_size * 8)
    out = bytearray(rom)
    for i, value in enumerate(values):
        if not 0 <= value < limit:
            raise ValueError(f"pointer {value} does not fit in {entry_size} bytes")
        start = base + i * entry_size
        out[start : start + entry_size] = value.to_bytes(entry_size, endianness)
    return bytes(out)
