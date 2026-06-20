"""Minimal ``.tbl`` (Thingy/Atlas-style) character-table codec.

Lines are ``HEX=text`` where HEX is one or more bytes (e.g. ``41=A`` or
``00FF=...``). Blank lines and ``#`` comments are ignored. Decoding uses
longest-match so multi-byte glyphs win over single bytes; encoding is the
inverse, preferring the longest source substring that maps to a sequence.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Table:
    decode_map: dict[bytes, str] = field(default_factory=dict)
    encode_map: dict[str, bytes] = field(default_factory=dict)

    @property
    def max_seq_len(self) -> int:
        return max((len(seq) for seq in self.decode_map), default=1)

    @property
    def max_text_len(self) -> int:
        return max((len(text) for text in self.encode_map), default=1)

    def decode(self, data: bytes) -> str:
        out: list[str] = []
        i = 0
        n = len(data)
        max_len = self.max_seq_len
        while i < n:
            matched = False
            for length in range(min(max_len, n - i), 0, -1):
                seq = data[i : i + length]
                if seq in self.decode_map:
                    out.append(self.decode_map[seq])
                    i += length
                    matched = True
                    break
            if not matched:
                raise KeyError(f"no table entry for byte 0x{data[i]:02X} at offset {i}")
        return "".join(out)

    def encode(self, text: str) -> bytes:
        out = bytearray()
        i = 0
        n = len(text)
        max_len = self.max_text_len
        while i < n:
            matched = False
            for length in range(min(max_len, n - i), 0, -1):
                chunk = text[i : i + length]
                if chunk in self.encode_map:
                    out.extend(self.encode_map[chunk])
                    i += length
                    matched = True
                    break
            if not matched:
                raise KeyError(f"no table entry for character {text[i]!r} at index {i}")
        return bytes(out)


def load_tbl(text: str) -> Table:
    table = Table()
    for lineno, raw in enumerate(text.splitlines(), start=1):
        line = raw.rstrip("\n")
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if "=" not in line:
            raise ValueError(f"line {lineno}: missing '=' in {raw!r}")
        hex_part, value = line.split("=", 1)
        hex_part = hex_part.strip()
        if len(hex_part) % 2 != 0:
            raise ValueError(f"line {lineno}: odd-length hex {hex_part!r}")
        try:
            seq = bytes.fromhex(hex_part)
        except ValueError as exc:
            raise ValueError(f"line {lineno}: bad hex {hex_part!r}") from exc
        table.decode_map[seq] = value
        # First definition wins for encoding so the table author controls
        # which byte sequence a glyph round-trips back to.
        table.encode_map.setdefault(value, seq)
    return table
