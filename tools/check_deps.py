"""Dependency-direction gate (NFR-M01, docs/05 §2).

A package may import only from its own layer or a lower one. Lower index = lower layer.
"""

from __future__ import annotations

import ast
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src" / "lockwise"

LAYERS: list[set[str]] = [
    {"errors"},
    {"adapters", "splitter", "parser", "classify"},
    {"schema", "context"},
    {"catalogue", "probe"},
    {"rules", "verdict"},
    {"estimate"},
    {"plan", "verify", "simulate"},
    {"policy"},
    {"report"},
    {"cli"},
]
LAYER_OF = {name: i for i, group in enumerate(LAYERS) for name in group}


def violations(src: Path = SRC) -> list[str]:
    found: list[str] = []
    for path in sorted(src.rglob("*.py")):
        rel = path.relative_to(src)
        pkg = rel.parts[0].removesuffix(".py")
        if pkg not in LAYER_OF:
            continue
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for node in ast.walk(tree):
            targets: list[str] = []
            if isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                targets = [node.module]
                if node.module == "lockwise":
                    targets = [f"lockwise.{a.name}" for a in node.names]
            elif isinstance(node, ast.Import):
                targets = [a.name for a in node.names]
            for target in targets:
                parts = target.split(".")
                if parts[0] != "lockwise" or len(parts) < 2 or parts[1] not in LAYER_OF:
                    continue
                if LAYER_OF[parts[1]] > LAYER_OF[pkg]:
                    found.append(
                        f"{rel}:{getattr(node, 'lineno', 0)}: '{pkg}' must not import '{parts[1]}'"
                    )
    return found


def main() -> int:
    bad = violations()
    for line in bad:
        print(line)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
