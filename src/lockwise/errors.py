"""Error registry as data (RULE-21, RULE-22). docs/15-error-catalogue.md is generated from it."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class ErrorSpec:
    code: str
    meaning: str
    exit_code: str  # a string because some codes depend on mode (e.g. "0 or 2")
    remedy: str


def _e(code: str, meaning: str, exit_code: str, remedy: str) -> ErrorSpec:
    return ErrorSpec(code, meaning, exit_code, remedy)


REGISTRY: tuple[ErrorSpec, ...] = (
    _e(
        "LW-C001",
        "Configuration file invalid (syntax or schema)",
        "3",
        "Point to the key and the expected type",
    ),
    _e("LW-C002", "Exception, directive or suppression has no reason", "3", 'Add `reason="…"`'),
    _e(
        "LW-C003",
        "Unknown rule identifier in configuration or directive",
        "3",
        "List near matches from `lockwise rules`",
    ),
    _e("LW-C004", "Conflicting or unsupported options", "3", "State which options conflict"),
    _e(
        "LW-C005",
        "Credential supplied as a command-line value",
        "3",
        "Use an environment variable, service file or `--password-file`",
    ),
    _e(
        "LW-C006",
        "Baseline file invalid or from an incompatible version",
        "3",
        "Regenerate with `baseline create`",
    ),
    _e(
        "LW-E001",
        "Container runtime missing or unusable",
        "4",
        "Install or start Docker/Podman; run `lockwise doctor`",
    ),
    _e(
        "LW-E002",
        "Connection failed",
        "4",
        "Check host, database and permissions (credentials are never echoed)",
    ),
    _e(
        "LW-E003",
        "Safety interlock refused the target",
        "4",
        "The message names the failed check (flag, confirmation, replica, scratch marker, other clients)",
    ),
    _e(
        "LW-E004",
        "No catalogue for the requested version",
        "4",
        "List available versions and tiers",
    ),
    _e(
        "LW-E005",
        "Catalogue integrity check failed (hash mismatch)",
        "4",
        "Reinstall; do not use the catalogue",
    ),
    _e(
        "LW-E006",
        "Requested target is newer or older than the parser can handle",
        "4",
        "State the parser's version and the supported range",
    ),
    _e(
        "LW-E007",
        "Resource cap exceeded (memory, disk, run time)",
        "4",
        "Raise the cap or reduce the size",
    ),
    _e("LW-E008", "Evidence archive unavailable offline", "4", "Run once online or omit `--raw`"),
    _e("LW-I001", "SQL syntax error", "3", "Location and the parser's message"),
    _e("LW-I002", "File missing, unreadable or not decodable", "3", "Check the path and encoding"),
    _e(
        "LW-I003",
        "`psql` include or variable unresolved",
        "0 or 2",
        "Supply the file or value; affected statements are `UNKNOWN`",
    ),
    _e("LW-I004", "Migration layout not recognised", "3", "Name the layout with `--layout`"),
    _e(
        "LW-I005",
        "Input contains an unterminated construct (string, comment, dollar quote)",
        "3",
        "Location of the opening token",
    ),
    _e(
        "LW-P001",
        "Plan could not be verified (infrastructure)",
        "5",
        "Reason and what was not checked",
    ),
    _e(
        "LW-P002",
        "Plan failed verification",
        "5",
        "The failed check, the observed and expected values",
    ),
    _e("LW-P003", "No pattern applies, or preconditions not met", "0", "Name the precondition"),
    _e(
        "LW-S001",
        "Simulation budget exceeded",
        "5 (when budgets enforced)",
        "Report shows the measurement",
    ),
    _e(
        "LW-S002",
        "Cleanup incomplete",
        "4",
        "List the leftover resources and the command that removes them",
    ),
    _e(
        "LW-X001",
        "Internal error (a defect)",
        "70",
        "Print a bug-report template; no input content is included unless `--include-input`",
    ),
)

BY_CODE: dict[str, ErrorSpec] = {e.code: e for e in REGISTRY}


class LockwiseError(Exception):
    """An error with a registered code. Message never contains credentials (RULE-09)."""

    def __init__(self, code: str, detail: str = "", location: str | None = None) -> None:
        if code not in BY_CODE:
            raise KeyError(f"unregistered error code {code}")
        self.spec = BY_CODE[code]
        self.detail = detail
        self.location = location
        loc = f" at {location}" if location else ""
        super().__init__(f"{code}: {self.spec.meaning}{loc}" + (f" ({detail})" if detail else ""))


def render_catalogue() -> str:
    """Render docs/15-error-catalogue.md from the registry."""
    rows = "\n".join(f"| {e.code} | {e.meaning} | {e.exit_code} | {e.remedy} |" for e in REGISTRY)
    return f"""# 15 · Error catalogue

<!-- GENERATED from src/lockwise/errors.py by tools/gen_docs.py. Do not edit by hand. -->

Every error carries: a **code**, one sentence, the **location** in the input (file, line, column) where there is one, and a **remedy** (NFR-U03). Codes are stable (RULE-22) and never reused.

Families: `LW-C` configuration · `LW-E` environment · `LW-I` input · `LW-P` plan · `LW-S` simulation · `LW-X` internal.

| Code | Meaning | Exit code | Remedy shown |
|---|---|---|---|
{rows}

Notes
- Findings (rules) and errors are different things. A rule says something about the user's migration; an error says the tool could not do its job.
- An `LW-I003` makes the affected statements `UNKNOWN`; it is an error only if the user asked for strict mode (`--strict-input`).
"""
