#!/usr/bin/env python3
"""Audit the standard and extra Pokémon Gold font's character-slot capacity."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHARMAP = ROOT / "constants" / "charmap.asm"
START = "; Actual characters (from gfx/font/font.png)"
END = "; Japanese control characters"
ENTRY = re.compile(r'^\s*charmap\s+"((?:[^"\\]|\\.)*)",\s*\$([0-9a-fA-F]{2})', re.M)
GREEK_BASE = (
    "ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩ"
    "αβγδεζηθικλμνξοπρσςτυφχψω"
)
GREEK_ACCENTED = "ΆΈΉΊΌΎΏάέήίόύώΪΫϊϋΐΰ"
GREEK_LATIN_ALIASES = {
    "Α": "A", "Β": "B", "Ε": "E", "Ζ": "Z", "Η": "H", "Ι": "I",
    "Κ": "K", "Μ": "M", "Ν": "N", "Ο": "O", "Ρ": "P", "Τ": "T",
    "Υ": "Y", "Χ": "X",
}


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
    reserved_diacritics = {0xE4, 0xE5}
    missing_slots = sorted(expected - occupied - reserved_diacritics)
    duplicate_slots = sorted(
        byte for byte in occupied if sum(1 for _, code in entries if code == byte) > 1
    )
    mapped_glyphs = {glyph for glyph, _ in entries}
    missing_greek_base = [
        char for char in GREEK_BASE
        if char not in mapped_glyphs and char not in GREEK_LATIN_ALIASES
    ]

    extra_start = source.find("; Actual characters (from gfx/font/font_extra.png)")
    extra_end = source.find("; Actual characters (from gfx/font/font_battle_extra.png)", extra_start)
    if extra_start < 0 or extra_end < 0:
        raise SystemExit("ERROR: extra-font section boundaries not found")
    extra_section = source[extra_start:extra_end]
    extra_unused = []
    for line in extra_section.splitlines():
        if "unused" not in line:
            continue
        match = re.search(r'charmap\s+"([^"]+)",\s*\$([0-9a-fA-F]{2})', line)
        if match is None:
            continue
        byte = int(match.group(2), 16)
        if 0x63 <= byte <= 0x78:
            extra_unused.append((match.group(1), byte))

    print(f"Standard font slots: {len(expected)} ($80-$FF)")
    print(f"Mapped slots: {len(occupied)}; free slots: {len(missing_slots)}")
    print("Reserved diacritic slots: " + ", ".join(f"0x{byte:02X}" for byte in sorted(reserved_diacritics)))
    print(f"Duplicate byte assignments: {len(duplicate_slots)}")
    print(f"Greek base glyphs still needing artwork: {len(missing_greek_base)}")
    print(f"Greek accented forms needing compositor encoding: {len(GREEK_ACCENTED)}")
    print(f"Uppercase Greek letters proposed to reuse Latin tiles: {len(GREEK_LATIN_ALIASES)}")
    print(f"Explicitly unused extra-font slots in loaded range $63-$78: {len(extra_unused)}")
    if extra_unused:
        print("Extra-font candidates: " + ", ".join(f"0x{byte:02X}" for _, byte in extra_unused))
    if missing_slots:
        print("Unmapped bytes: " + ", ".join(f"0x{byte:02X}" for byte in missing_slots))
    if duplicate_slots:
        print("Duplicate bytes: " + ", ".join(f"0x{byte:02X}" for byte in duplicate_slots))
    if missing_greek_base:
        print("Base glyphs needing artwork: " + "".join(missing_greek_base))

    if duplicate_slots:
        raise SystemExit("ERROR: standard font map has duplicate byte assignments")


if __name__ == "__main__":
    main()
