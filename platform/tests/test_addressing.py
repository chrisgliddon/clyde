from __future__ import annotations

import pytest

from romtools.addressing import MapMode, pc_to_snes, snes_to_pc


@pytest.mark.parametrize(
    ("offset", "expected"),
    [(0x000000, 0x008000), (0x007FFF, 0x00FFFF), (0x008000, 0x018000), (0x038000, 0x078000)],
)
def test_lorom_pc_to_snes(offset: int, expected: int) -> None:
    assert pc_to_snes(offset, MapMode.LOROM) == expected


@pytest.mark.parametrize("offset", [0x000000, 0x007FFF, 0x008000, 0x03ABCD, 0x0F1234])
def test_lorom_roundtrip(offset: int) -> None:
    assert snes_to_pc(pc_to_snes(offset, MapMode.LOROM), MapMode.LOROM) == offset


@pytest.mark.parametrize(
    ("offset", "expected"),
    [(0x000000, 0xC00000), (0x00FFFF, 0xC0FFFF), (0x010000, 0xC10000)],
)
def test_hirom_pc_to_snes(offset: int, expected: int) -> None:
    assert pc_to_snes(offset, MapMode.HIROM) == expected


@pytest.mark.parametrize("offset", [0x000000, 0x00FFFF, 0x010000, 0x1FABCD])
def test_hirom_roundtrip(offset: int) -> None:
    assert snes_to_pc(pc_to_snes(offset, MapMode.HIROM), MapMode.HIROM) == offset


def test_negative_offset_rejected() -> None:
    with pytest.raises(ValueError):
        pc_to_snes(-1)
