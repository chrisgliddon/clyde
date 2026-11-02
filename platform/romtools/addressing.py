"""SNES address <-> file-offset conversion for LoROM and HiROM.

PC offset = byte index into the headerless ROM image.
SNES address = 24-bit CPU address ($bbHHLL).

References: snes.nesdev.org "Memory map", wiki.superfamicom.org.
"""

from __future__ import annotations

from enum import StrEnum


class MapMode(StrEnum):
    LOROM = "lorom"
    HIROM = "hirom"


def pc_to_snes(offset: int, mode: MapMode = MapMode.LOROM) -> int:
    """Map a headerless file offset to a canonical SNES CPU address."""
    if offset < 0:
        raise ValueError("offset must be non-negative")
    if mode is MapMode.LOROM:
        return ((offset << 1) & 0xFF0000) | (offset & 0x7FFF) | 0x8000
    if mode is MapMode.HIROM:
        return offset | 0xC00000
    raise ValueError(f"unsupported map mode: {mode}")


def snes_to_pc(address: int, mode: MapMode = MapMode.LOROM) -> int:
    """Map a SNES CPU address back to a headerless file offset."""
    if address < 0:
        raise ValueError("address must be non-negative")
    if mode is MapMode.LOROM:
        return ((address & 0x7F0000) >> 1) | (address & 0x7FFF)
    if mode is MapMode.HIROM:
        return address & 0x3FFFFF
    raise ValueError(f"unsupported map mode: {mode}")
