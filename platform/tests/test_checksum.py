from __future__ import annotations

import pytest

from romtools.addressing import MapMode
from romtools.checksum import compute_checksum, fix_checksum


def _blank_rom(size: int = 0x8000) -> bytes:
    return bytes(size)


def test_complement_is_inverse_of_checksum() -> None:
    rom = fix_checksum(_blank_rom(), MapMode.LOROM)
    field = 0x7FC0 + 0x1C
    complement = int.from_bytes(rom[field : field + 2], "little")
    checksum = int.from_bytes(rom[field + 2 : field + 4], "little")
    assert complement == checksum ^ 0xFFFF


def test_fix_is_idempotent_and_stable() -> None:
    rom = bytearray(_blank_rom())
    rom[0x100] = 0xAB
    rom[0x2000] = 0xCD
    fixed_once = fix_checksum(bytes(rom), MapMode.LOROM)
    fixed_twice = fix_checksum(fixed_once, MapMode.LOROM)
    assert fixed_once == fixed_twice
    # A fixed ROM already carries its correct checksum value.
    assert compute_checksum(fixed_once, MapMode.LOROM) == int.from_bytes(
        fixed_once[0x7FC0 + 0x1E : 0x7FC0 + 0x20], "little"
    )


def test_non_power_of_two_rejected() -> None:
    with pytest.raises(ValueError):
        compute_checksum(bytes(0x8000 + 1), MapMode.LOROM)
