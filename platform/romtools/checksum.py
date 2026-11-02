"""SNES internal header checksum.

The header lives at file offset 0x7FC0 (LoROM) or 0xFFC0 (HiROM). Bytes
0x1C..0x1D hold the checksum complement, 0x1E..0x1F the checksum, both
little-endian.

Checksum = (sum of every ROM byte) & 0xFFFF, computed with the complement
field forced to 0xFFFF and the checksum field to 0x0000. Complement is the
bitwise inverse. Only power-of-two ROM sizes are handled here; mirrored
non-power-of-two layouts are out of scope for the MVP.
"""

from __future__ import annotations

from .addressing import MapMode

_HEADER_OFFSET = {MapMode.LOROM: 0x7FC0, MapMode.HIROM: 0xFFC0}
_CHECKSUM_FIELD = 0x1C  # complement (2 bytes) + checksum (2 bytes)


def _is_power_of_two(n: int) -> bool:
    return n > 0 and (n & (n - 1)) == 0


def compute_checksum(rom: bytes, mode: MapMode = MapMode.LOROM) -> int:
    """Return the 16-bit checksum the header *should* contain."""
    if not _is_power_of_two(len(rom)):
        raise ValueError("non-power-of-two ROM sizes are not supported yet")
    header = _HEADER_OFFSET[mode]
    field = header + _CHECKSUM_FIELD
    if field + 4 > len(rom):
        raise ValueError("ROM too small to contain a header at the given map mode")
    total = sum(rom)
    # Neutralise whatever currently sits in the 4 checksum bytes, then add the
    # canonical placeholders (complement 0xFFFF, checksum 0x0000).
    total -= sum(rom[field : field + 4])
    total += 0xFF + 0xFF
    return total & 0xFFFF


def fix_checksum(rom: bytes, mode: MapMode = MapMode.LOROM) -> bytes:
    """Return a copy of ``rom`` with a corrected checksum/complement pair."""
    checksum = compute_checksum(rom, mode)
    complement = checksum ^ 0xFFFF
    out = bytearray(rom)
    field = _HEADER_OFFSET[mode] + _CHECKSUM_FIELD
    out[field : field + 2] = complement.to_bytes(2, "little")
    out[field + 2 : field + 4] = checksum.to_bytes(2, "little")
    return bytes(out)
