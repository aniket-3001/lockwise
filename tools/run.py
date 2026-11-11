"""Task runner (Windows has no make; the Makefile calls this).

Usage: python tools/run.py gates|lint|types|test|all
"""

from __future__ import annotations

import subprocess
import sys

PY = sys.executable
TASKS: dict[str, list[list[str]]] = {
    "gates": [
        [PY, "tools/gen_docs.py", "--check"],
        [PY, "tools/check_deps.py"],
        [PY, "tools/claims.py"],
    ],
    "lint": [[PY, "-m", "ruff", "check", "."], [PY, "-m", "ruff", "format", "--check", "."]],
    "types": [[PY, "-m", "mypy"]],
    "test": [[PY, "-m", "pytest", "-q", "-m", "not server"]],
}
TASKS["all"] = TASKS["gates"] + TASKS["lint"] + TASKS["types"] + TASKS["test"]


def main(argv: list[str]) -> int:
    name = argv[0] if argv else "all"
    if name not in TASKS:
        print(f"unknown task {name}; choose from {sorted(TASKS)}")
        return 3
    worst = 0
    for cmd in TASKS[name]:
        print("$", " ".join(cmd[1:]))
        worst = max(worst, subprocess.call(cmd))
    return worst


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
