"""Regenerate (or --check) documents generated from program data (RULE-21)."""

from __future__ import annotations

import sys
from pathlib import Path

from lockwise.errors import render_catalogue

ROOT = Path(__file__).resolve().parent.parent
GENERATED = {ROOT / "docs" / "15-error-catalogue.md": render_catalogue}


def main(argv: list[str]) -> int:
    check = "--check" in argv
    stale = 0
    for path, render in GENERATED.items():
        text = render()
        current = path.read_text(encoding="utf-8") if path.exists() else None
        if current == text:
            continue
        if check:
            print(f"STALE generated doc: {path.relative_to(ROOT)} (run tools/gen_docs.py)")
            stale += 1
        else:
            path.write_text(text, encoding="utf-8", newline="\n")
            print(f"wrote {path.relative_to(ROOT)}")
    return 1 if stale else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
