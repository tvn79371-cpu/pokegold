#!/usr/bin/env python3
"""Extract literal game text for the Greek localization workflow.

This deliberately extracts only literal arguments to the RGBDS `text` macro.
Dynamic text commands (text_ram, text_decimal, etc.) remain in the source and
are not rewritten or guessed by this tool.
"""
from __future__ import annotations

import argparse
import csv
import re
from pathlib import Path

TEXT_LINE = re.compile(r'^\s*text\s+"((?:[^"\\]|\\.)*)"(?:\s*;.*)?$')
LABEL_LINE = re.compile(r'^([A-Za-z_][A-Za-z0-9_]*::?)')


def source_files(root: Path):
    for base in (root / "data" / "text", root / "data" / "maps"):
        if base.exists():
            yield from sorted(base.rglob("*.asm"))


def extract(path: Path, root: Path):
    label = ""
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        match = LABEL_LINE.match(line)
        if match:
            label = match.group(1)
        match = TEXT_LINE.match(line)
        if match:
            yield root.as_posix(), path.relative_to(root).as_posix(), number, label, match.group(1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("."))
    args = parser.parse_args()
    root = args.root.resolve()
    writer = csv.writer(__import__("sys").stdout, delimiter="\t", lineterminator="\n")
    writer.writerow(("root", "file", "line", "label", "text"))
    for path in source_files(root):
        for record in extract(path, root):
            writer.writerow(record[1:])


if __name__ == "__main__":
    main()
