"""The plan's headline CI guarantee: extract -> reinsert is byte-identical
when the translation equals the source (plan §9)."""

from __future__ import annotations

from romtools.roundtrip import StringTableDef, extract_strings, reinsert_strings
from romtools.tbl import load_tbl

# A tiny uppercase + terminator table.
TBL = "".join(f"{0x41 + i:02X}={chr(0x41 + i)}\n" for i in range(26)) + "00=<end>\n"
TABLE = load_tbl(TBL)


def _fixture_rom() -> bytes:
    """0x8000-byte ROM with a 4-record, 6-byte fixed-cell name table at 0x40."""
    rom = bytearray(0x8000)
    names = [b"CAINE", b"FOX", b"LUA", b"NESS"]
    base = 0x40
    record_size = 6
    for i, name in enumerate(names):
        cell = name + b"\x00" * (record_size - len(name))
        rom[base + i * record_size : base + (i + 1) * record_size] = cell
    return bytes(rom)


def _table_def() -> StringTableDef:
    return StringTableDef(
        name="snes.fixture.officers",
        base=0x40,
        record_size=6,
        count=4,
        table=TABLE,
        field="name",
        terminator=0x00,
    )


def test_extract_reads_expected_names() -> None:
    strings = extract_strings(_fixture_rom(), _table_def())
    assert strings["snes.fixture.officers.0000.name"] == "CAINE"
    assert strings["snes.fixture.officers.0003.name"] == "NESS"


def test_reinsert_source_is_byte_identical() -> None:
    rom = _fixture_rom()
    table_def = _table_def()
    strings = extract_strings(rom, table_def)
    rebuilt = reinsert_strings(rom, table_def, strings)
    assert rebuilt == rom


def test_translation_only_touches_its_record() -> None:
    rom = _fixture_rom()
    table_def = _table_def()
    strings = extract_strings(rom, table_def)
    strings["snes.fixture.officers.0001.name"] = "WOLF"  # was FOX
    rebuilt = reinsert_strings(rom, table_def, strings)
    assert extract_strings(rebuilt, table_def)["snes.fixture.officers.0001.name"] == "WOLF"
    # Records 0, 2, 3 are untouched.
    assert rebuilt[0x40:0x46] == rom[0x40:0x46]
    assert rebuilt[0x52:0x58] == rom[0x52:0x58]
