#!/usr/bin/env python3
"""Validate the structure and safety of the prepared Greek localization batch.

This checks translation-source integrity only. It does not claim that strings are
integrated into the ROM or that Greek glyphs are supported by the game renderer.
"""
from __future__ import annotations

import csv
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TSV = ROOT / "docs" / "greek-first-batch.tsv"
EXPECTED = ["label", "source_file", "english", "greek", "status"]
PLACEHOLDER = re.compile(r"@|\([^)]*\)")
LABEL = re.compile(r"(?m)^([A-Za-z_][A-Za-z0-9_]*)::[ \t]*(?:;.*)?$")
SOURCE_DYNAMIC = re.compile(r"(?m)^\s*(text_ram|text_decimal)\s+([^;\n]+?)(?:\s*;.*)?$")
DYNAMIC_TOKEN = re.compile(r"\((?:text_ram|text_decimal)\s+[^)]*\)")
VISIBLE_PLACEHOLDER = re.compile(r"@|\((?:text_ram|text_decimal)\s+[^)]*\)")


def fail(message: str) -> None:
    print(f"ERROR: {message}", file=sys.stderr)
    raise SystemExit(1)


def main() -> None:
    with TSV.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream, delimiter="\t")
        if reader.fieldnames != EXPECTED:
            fail(f"unexpected TSV columns: {reader.fieldnames!r}")
        rows = list(reader)

    if not rows:
        fail("translation batch is empty")

    seen: set[str] = set()
    checked_sources: dict[str, set[str]] = {}
    source_cache: dict[str, str] = {}
    for number, row in enumerate(rows, start=2):
        label = row["label"]
        source_file = row["source_file"]
        english = row["english"]
        greek = row["greek"]

        if not label or label in seen:
            fail(f"line {number}: missing or duplicate label {label!r}")
        seen.add(label)

        if row["status"] != "prepared-not-integrated":
            fail(f"line {number} ({label}): unexpected status {row['status']!r}")
        if not greek.strip():
            fail(f"line {number} ({label}): empty Greek translation")
        if unicodedata.normalize("NFC", greek) != greek:
            fail(f"line {number} ({label}): Greek text is not Unicode NFC")

        source_path = ROOT / source_file
        if not source_path.is_file():
            fail(f"line {number} ({label}): source file not found: {source_file}")
        if source_file not in source_cache:
            source_cache[source_file] = source_path.read_text(encoding="utf-8")
            checked_sources[source_file] = set(LABEL.findall(source_cache[source_file]))
        source = source_cache[source_file]

        if label not in checked_sources[source_file]:
            fail(f"line {number} ({label}): label not found in {source_file}")

        label_match = re.search(
            rf"(?m)^{re.escape(label)}::[ \t]*(?:;.*)?$", source
        )
        if label_match is None:
            fail(f"line {number} ({label}): could not locate source block")
        next_label = re.search(
            r"(?m)^[A-Za-z_][A-Za-z0-9_]*::[ \t]*(?:;.*)?$",
            source[label_match.end():],
        )
        block_end = label_match.end() + next_label.start() if next_label else len(source)
        source_block = source[label_match.start():block_end]
        source_dynamic = [
            f"({match.group(1)} {match.group(2).strip()})"
            for match in SOURCE_DYNAMIC.finditer(source_block)
        ]
        english_dynamic = DYNAMIC_TOKEN.findall(english)
        if source_dynamic != english_dynamic:
            fail(
                f"line {number} ({label}): dynamic text commands do not match "
                f"the source: {source_dynamic!r} != {english_dynamic!r}"
            )

        english_tokens = PLACEHOLDER.findall(english)
        greek_tokens = PLACEHOLDER.findall(greek)
        if english_tokens != greek_tokens:
            fail(
                f"line {number} ({label}): runtime placeholders/control markers "
                f"changed: {english_tokens!r} != {greek_tokens!r}"
            )

        for visual_line in greek.split("\\n"):
            visible = VISIBLE_PLACEHOLDER.sub("", visual_line)
            if len(visible) > 18:
                fail(
                    f"line {number} ({label}): visible Greek line exceeds "
                    f"18 tiles ({len(visible)}): {visible!r}"
                )

    print(f"Validated {len(rows)} prepared Greek strings; "
          f"{len(seen)} unique labels, source dynamic commands preserved, "
          "and visible lines fit the 18-tile textbox width.")
    print("NOTE: prepared source only; not integrated into the ROM.")


if __name__ == "__main__":
    main()
