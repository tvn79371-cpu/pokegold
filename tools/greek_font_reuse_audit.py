#!/usr/bin/env python3
"""Count source-text uses of glyph mappings that might be repurposed."""
from __future__ import annotations

import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEXT_LINE = re.compile(r'^\s*text\s+"((?:[^"\\]|\\.)*)"(?:\s*;.*)?$')
CONTRACTIONS = ("'d", "'l", "'m", "'r", "'s", "'t", "'v")
GERMAN = "ÄÖÜäöü"


def main() -> None:
    files = []
    for base in (ROOT / "data" / "text", ROOT / "data" / "maps"):
        if base.exists():
            files.extend(sorted(base.rglob("*.asm")))

    contraction_counts = Counter()
    german_counts = Counter()
    literal_count = 0
    for path in files:
        for line in path.read_text(encoding="utf-8").splitlines():
            match = TEXT_LINE.match(line)
            if not match:
                continue
            literal_count += 1
            value = match.group(1)
            for token in CONTRACTIONS:
                contraction_counts[token] += value.count(token)
            for char in GERMAN:
                german_counts[char] += value.count(char)

    print(f"Scanned {len(files)} text/map assembly files and {literal_count} text literals.")
    print("Apostrophe contractions:")
    for token in CONTRACTIONS:
        print(f"  {token}: {contraction_counts[token]}")
    print("German glyphs:")
    for char in GERMAN:
        print(f"  {char}: {german_counts[char]}")
    print("Counts are source occurrences, not proof that a mapping is safe to remove.")


if __name__ == "__main__":
    main()
