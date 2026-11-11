# 15 · Error catalogue

<!-- GENERATED from src/lockwise/errors.py by tools/gen_docs.py. Do not edit by hand. -->

Every error carries: a **code**, one sentence, the **location** in the input (file, line, column) where there is one, and a **remedy** (NFR-U03). Codes are stable (RULE-22) and never reused.

Families: `LW-C` configuration · `LW-E` environment · `LW-I` input · `LW-P` plan · `LW-S` simulation · `LW-X` internal.

| Code | Meaning | Exit code | Remedy shown |
|---|---|---|---|
| LW-C001 | Configuration file invalid (syntax or schema) | 3 | Point to the key and the expected type |
| LW-C002 | Exception, directive or suppression has no reason | 3 | Add `reason="…"` |
| LW-C003 | Unknown rule identifier in configuration or directive | 3 | List near matches from `lockwise rules` |
| LW-C004 | Conflicting or unsupported options | 3 | State which options conflict |
| LW-C005 | Credential supplied as a command-line value | 3 | Use an environment variable, service file or `--password-file` |
| LW-C006 | Baseline file invalid or from an incompatible version | 3 | Regenerate with `baseline create` |
| LW-E001 | Container runtime missing or unusable | 4 | Install or start Docker/Podman; run `lockwise doctor` |
| LW-E002 | Connection failed | 4 | Check host, database and permissions (credentials are never echoed) |
| LW-E003 | Safety interlock refused the target | 4 | The message names the failed check (flag, confirmation, replica, scratch marker, other clients) |
| LW-E004 | No catalogue for the requested version | 4 | List available versions and tiers |
| LW-E005 | Catalogue integrity check failed (hash mismatch) | 4 | Reinstall; do not use the catalogue |
| LW-E006 | Requested target is newer or older than the parser can handle | 4 | State the parser's version and the supported range |
| LW-E007 | Resource cap exceeded (memory, disk, run time) | 4 | Raise the cap or reduce the size |
| LW-E008 | Evidence archive unavailable offline | 4 | Run once online or omit `--raw` |
| LW-I001 | SQL syntax error | 3 | Location and the parser's message |
| LW-I002 | File missing, unreadable or not decodable | 3 | Check the path and encoding |
| LW-I003 | `psql` include or variable unresolved | 0 or 2 | Supply the file or value; affected statements are `UNKNOWN` |
| LW-I004 | Migration layout not recognised | 3 | Name the layout with `--layout` |
| LW-I005 | Input contains an unterminated construct (string, comment, dollar quote) | 3 | Location of the opening token |
| LW-P001 | Plan could not be verified (infrastructure) | 5 | Reason and what was not checked |
| LW-P002 | Plan failed verification | 5 | The failed check, the observed and expected values |
| LW-P003 | No pattern applies, or preconditions not met | 0 | Name the precondition |
| LW-S001 | Simulation budget exceeded | 5 (when budgets enforced) | Report shows the measurement |
| LW-S002 | Cleanup incomplete | 4 | List the leftover resources and the command that removes them |
| LW-X001 | Internal error (a defect) | 70 | Print a bug-report template; no input content is included unless `--include-input` |

Notes
- Findings (rules) and errors are different things. A rule says something about the user's migration; an error says the tool could not do its job.
- An `LW-I003` makes the affected statements `UNKNOWN`; it is an error only if the user asked for strict mode (`--strict-input`).
