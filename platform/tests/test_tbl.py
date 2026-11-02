from __future__ import annotations

import pytest

from romtools.tbl import load_tbl

TBL = """
# sample table
00=<end>
41=A
42=B
8140=W
81=?
"""


def test_decode_single_bytes() -> None:
    table = load_tbl("41=A\n42=B\n")
    assert table.decode(b"\x41\x42") == "AB"


def test_decode_prefers_longest_match() -> None:
    table = load_tbl(TBL)
    # 0x8140 is a two-byte glyph; it must beat the 0x81 single byte.
    assert table.decode(b"\x41\x81\x40\x42") == "AWB"
    assert table.decode(b"\x81") == "?"


def test_encode_roundtrips_simple_text() -> None:
    table = load_tbl("41=A\n42=B\n")
    assert table.encode(table.decode(b"\x41\x42")) == b"\x41\x42"


def test_encode_prefers_longest_text() -> None:
    table = load_tbl("41=A\n42=B\n2020=AB\n")
    # "AB" maps to a single 2-byte sequence, so encode prefers the longest text.
    assert table.encode("AB") == b"\x20\x20"


def test_unknown_byte_raises() -> None:
    table = load_tbl("41=A\n")
    with pytest.raises(KeyError):
        table.decode(b"\xff")


def test_odd_length_hex_rejected() -> None:
    with pytest.raises(ValueError):
        load_tbl("4=A\n")
