"""Claims registry check (RULE-18, docs/10 §5). Every claim must name an existing test or record."""

from __future__ import annotations

import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def check(path: Path = ROOT / "docs" / "claims.toml") -> list[str]:
    data = tomllib.loads(path.read_text(encoding="utf-8"))
    problems: list[str] = []
    for claim in data.get("claim", []):
        cid = claim.get("id", "<no id>")
        if not claim.get("text"):
            problems.append(f"{cid}: missing text")
        ref = claim.get("test")
        if not ref:
            problems.append(f"{cid}: no supporting test or evidence")
        elif "::" in ref:
            file, _, name = ref.partition("::")
            f = ROOT / file
            if not f.exists() or name not in f.read_text(encoding="utf-8"):
                problems.append(f"{cid}: test {ref} not found")
    return problems


def main() -> int:
    problems = check()
    for p in problems:
        print(p)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
