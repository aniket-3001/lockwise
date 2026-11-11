# 03 · Non-functional requirements

## 1. Correctness
| ID | Requirement |
|---|---|
| NFR-C01 | Predicted lock modes, rewrite and scan behaviour must match the server's observed behaviour for every shape and factor vector in the coverage manifest, on every supported version, in the verification suite. |
| NFR-C06 | The probe harness passes a known-answer suite, and every observation is backed by two independent signals (RULE-26). |
| NFR-C02 | `SAFE` is only produced with positive evidence for the exact shape and context. Anything else is `RISKY`, `UNSAFE` or `UNKNOWN`. |
| NFR-C03 | A verified safe plan must reach the same final schema and data as the original; verification failure prevents presentation. |
| NFR-C04 | The parser is PostgreSQL's own; syntax coverage is not approximated. |
| NFR-C05 | Estimates are accompanied by an error band measured on the calibration corpus. |

## 2. Safety
| ID | Requirement |
|---|---|
| NFR-S01 | No operation writes to a database that has not been explicitly designated disposable. |
| NFR-S02 | Credentials are never logged or stored. |
| NFR-S03 | Read-only collection cannot change data or schema, and cannot hold locks beyond its timeouts. |
| NFR-S04 | Generated SQL is quoted and escaped using the server's own quoting rules; identifiers and literals from the input are never concatenated unsafely. |
| NFR-S05 | The tool never executes migration SQL outside a disposable server. |
| NFR-S06 | Containers are created with resource limits, no host mounts beyond a temporary workspace, no exposure beyond the loopback interface, and no outbound network. |
| NFR-S07 | Migration SQL is treated as untrusted input: static analysis never executes it, and execution happens only in containers meeting NFR-S06. |
| NFR-S08 | Passwords and secret-bearing connection strings are never accepted as command-line values. |

## 3. Reliability
| ID | Requirement |
|---|---|
| NFR-R01 | No input may crash the tool; malformed or hostile SQL yields a diagnostic. |
| NFR-R02 | Every external call (container start, connection, probe) has a timeout and is cleaned up on failure or interruption. |
| NFR-R03 | A failing statement, file or probe in a batch is reported and does not abort the rest. |
| NFR-R04 | Analysis, planning, generated data and workload schedules are deterministic for a given input, catalogue, configuration and seed; ordering never depends on hash iteration or thread scheduling. Measured timings vary and are reported with their variation. |

## 4. Performance (targets)
| ID | Target |
|---|---|
| NFR-P01 | Offline analysis of a 1,000-statement migration set: under 5 seconds. |
| NFR-P02 | Process start to first output for a single statement: under 1 second. Heavy imports (container, reporting, simulation) are loaded lazily. |
| NFR-P03 | Catalogue load: under 500 ms; shipped lookup tier under 5 MiB per major version, compressed (the raw evidence archive is separate and on demand). |
| NFR-P04 | A simulation of a 1,000,000-row table with a moderate workload: completes within a configurable run time, reporting progress. |
| NFR-P05 | Plan verification of a typical plan on a 100,000-row table: under 2 minutes. |

## 5. Portability
| ID | Requirement |
|---|---|
| NFR-X01 | Runs on Linux, macOS and Windows; simulation requires a container runtime, analysis does not. |
| NFR-X02 | Supports PostgreSQL major versions in two tiers (05 §3.6): every community-supported major, fully maintained; older majors back to 12, frozen. Supported versions never exceed what the parser binding can parse. |
| NFR-X03 | Report schemas and the catalogue format are versioned; changes are backwards compatible or accompanied by a migration. |
| NFR-X04 | Results do not depend on locale or time zone. |

## 6. Usability
| ID | Requirement |
|---|---|
| NFR-U01 | Every finding states: what the statement does, why it is risky, what the evidence is, and what to do. |
| NFR-U02 | Output is readable without documentation: verdict first, then evidence, then advice. |
| NFR-U03 | Errors include a code, a sentence, the location in the input, and a remedy. |
| NFR-U04 | `--help` for each command shows a runnable example. |
| NFR-U05 | Colour disables automatically when output is not a terminal. |
| NFR-U06 | The HTML report works offline and without scripts being fetched from elsewhere; it is accessible by keyboard and screen reader and meets WCAG 2.1 AA contrast. |
| NFR-U07 | The README scenarios work verbatim from a clean checkout using the demo environment. |

## 7. Documentation
| ID | Requirement |
|---|---|
| NFR-D01 | Every behavioural claim in documentation links to a test or catalogue entry. |
| NFR-D02 | Rule documentation is generated from the rule definitions. |
| NFR-D03 | Known limitations are listed with the verdict or message the user will see. |

## 8. Maintainability
| ID | Requirement |
|---|---|
| NFR-M01 | Modules have one-directional dependencies: parsing, schema model, catalogue, rules, estimation, simulation, planning, verification, reporting, interfaces. |
| NFR-M02 | Static typing is enforced in strict mode; formatting and lint checks pass with warnings as errors. Mutation testing (Linux CI only) is exempt from the cross-platform requirement. |
| NFR-M03 | Each rule is a small, independent unit with its own tests and evidence references. |
| NFR-M04 | Comments explain why, not what. |
| NFR-M05 | A contributor can build, test and run every command from a clean checkout using only the documented commands. |

## 9. Observability
| ID | Requirement |
|---|---|
| NFR-O01 | `--verbose` shows phases, catalogue entries consulted and schema-context sources used. |
| NFR-O02 | Simulation and verification runs keep a structured log, including container versions and configuration, stored with the report. |

## 10. Licensing and supply chain
| ID | Requirement |
|---|---|
| NFR-L01 | Released under a permissive open-source licence; dependency licences recorded and compatible. |
| NFR-L02 | Dependencies are audited for known vulnerabilities; container images are pinned by version tag and digest recorded in provenance. |
