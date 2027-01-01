#!/usr/bin/env python3
"""Audit the standard Pokémon Gold font's character-slot capacity."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHARMAP = ROOT / "constants" / "charmap.asm"
START = "; Actual characters (from gfx/font/font.png)"
END = "; Japanese control characters"
ENTRY = re.compile(r'^\s*charmap\s+"((?:[^"\\]|\\.)*)",\s*\$([0-9a-fA-F]{2})', re.M)
GREEK = (
    "ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩ"
    "αβγδεζηθικλμνξοπρσςτυφχψω"
    "ΆΈΉΊΌΎΏάέήίόύώΪΫϊϋ"
)


def main() -> None:
    source = CHARMAP.read_text(encoding="utf-8")
    start = source.find(START)
    end = source.find(END, start + len(START))
    if start < 0 or end < 0:
        raise SystemExit("ERROR: standard font section boundaries not found")

    section = source[start:end]
    entries = [(glyph, int(byte, 16)) for glyph, byte in ENTRY.findall(section)]
    occupied = {byte for _, byte in entries}
    expected = set(range(0x80, 0x100))
    reserved_diacritics = {0xE4, 0xE5}  # Japanese handakuten and dakuten
    missing_slots = sorted(expected - occupied - reserved_diacritics)
    duplicate_slots = sorted(
        byte for byte in occupied if sum(1 for _, code in entries if code == byte) > 1
    )
    mapped_glyphs = {glyph for glyph, _ in entries}
    missing_greek = [char for char in GREEK if char not in mapped_glyphs]

    print(f"Standard font slots: {len(expected)} ($80-$FF)")
    print(f"Mapped slots: {len(occupied)}; free slots: {len(missing_slots)}")
    print("Reserved diacritic slots: " + ", ".join(f"0x{byte:02X}" for byte in sorted(reserved_diacritics)))
    print(f"Duplicate byte assignments: {len(duplicate_slots)}")
    print(f"Required Greek glyphs not mapped: {len(missing_greek)}")
    if missing_slots:
        print("Unmapped bytes: " + ", ".join(f"0x{byte:02X}" for byte in missing_slots))
    if duplicate_slots:
        print("Duplicate bytes: " + ", ".join(f"0x{byte:02X}" for byte in duplicate_slots))
    if missing_greek:
        print("Missing Greek: " + "".join(missing_greek))

    if duplicate_slots:
        raise SystemExit("ERROR: standard font map has duplicate byte assignments")


if __name__ == "__main__":
    main()
