# 13 · Delivery plan

Ordered by dependency and value. Each milestone ends with an exit check that is run, not asserted. The product is usable after every milestone.

## 1. Repository layout
```
lockwise/
  pyproject.toml
  src/lockwise/
    splitter/  parser/  classify/  schema/  catalogue/  probe/  rules/
    estimate/  plan/  verify/  simulate/  policy/  report/  adapters/  cli/
  catalogue/                shipped observation records per server version, manifest, hashes
  patterns/                 safe-plan pattern documents
  probes/                   probe templates
  tests/                    unit, property, server, interface, safety
  corpus/                   real-world migrations, calibration corpus
  demo/                     compose file, sample schema, workload, walk-through
  action/                   GitHub Action
  docs/                     this documentation; claims.toml (created in M0)
  Makefile                  test, test-server, test-all-versions, verify-catalogue, mutate, claims
```

## 2. Milestones

| # | Milestone | Content | Exit check |
|---|---|---|---|
| M0 | Foundations | Package, strict typing, lint gates, dependency-direction gate, rule and error registries as data (15), claims script, CI skeleton, container fixture; **parser-binding licence decision (D-01)** | `make test` runs and fails on a seeded defect; D-01 recorded |
| M1 | Parse and split | Splitter, parser wrapper, classifier with factor extraction, support-matrix data and generator | Corpus parses; unsupported shapes yield `UNKNOWN` |
| M2 | Probe harness | Observation methods (05 §3.3), **known-answer suite (L0)**, probe templates for the slice shapes, record format with provenance and stable identifiers | L0 green; records reproduce on two consecutive runs |
| M3 | **Vertical slice** | End to end for two statement families only (`ALTER COLUMN TYPE` and `CREATE INDEX`, concurrent and not) on one latest and one older version: catalogue records and coverage manifest, lookup, verdict algorithm, `check` with text output, one verified plan (P08), and the L3 pipeline test. | AC-01 and AC-07 pass; **design audit re-run** (17 §E) and any model changes folded back into the docs before breadth begins |
| M3b | Catalogue breadth | Remaining table, index and constraint shapes across all supported versions; lock conflict table; full type-change matrix | `verify-catalogue` clean; L3 green for these shapes |
| M4 | Rule engine | Rule framework, core rules (tables, indexes, constraints, locks), verdict and severity logic, text and JSON reports | Rule tests (positive and negative on real servers) green |
| M5 | Schema context | Live connection, dump files, replay; statistics file and collector with read-only interlocks | Context-dependent rules decide correctly; safety tests green |
| M6 | Estimation | Scaling curves, error bands, hardware calibration, queue model | Estimator accuracy within bands |
| M7 | Transactions and queue | Cumulative lock tracking, timeout hygiene, lock-queue hazard, timeline output | Scenario tests green |
| M8 | Data and compatibility rules | Data-statement rules, compatibility rules, partition rules, operations rules | Rule tests green |
| M9 | Safe plans | Pattern library P01–P20, retry wrappers, backfill generator, step explanations | Patterns generate correct SQL for all fixtures |
| M10 | Verification | Scratch-server verifier: schema and data comparison, budgets, idempotence, rollback, failure injection | Every pattern verifies on every version |
| M11 | Simulation | Orchestrator, data generator, workload driver, timeline capture, reports with charts | Scenario tests with known outcomes green; cleanup tests green |
| M12 | Policy and workflow | Configuration, directives, exceptions with reasons, baseline, diff mode, SARIF, Markdown, HTML | Interface tests green |
| M13 | Integrations | GitHub Action, pre-commit hook, migration-tool adapters, packaging, container image | End-to-end pull-request scenario |
| M14 | Demo and catalogue viewer | One-command demo with walk-through, static catalogue browser | A reviewer reproduces AC-01 to AC-08 from the README |
| M15 | Hardening | Mutation testing to threshold, coverage floors, fuzzing, full-version runs, claims complete | Release gate in the [verification plan](10-verification-plan.md) |
| M16 | Optional extensions | Custom rule plugins, user catalogue layers, additional statement families, extra adapters | Each extension passes the same suites |

## 3. Releases
The 100-plus MUST requirements do not gate one release. The product is the same; the gates are staged.

| Release | Contains | Gate |
|---|---|---|
| **0.1 Analyse** | M0–M5, M7 (core): `check`, catalogue for table/index/constraint shapes, verdicts, policy basics, text/JSON/SARIF | Acceptance AC-01–AC-12 for covered shapes; L0–L4, L8 green |
| **0.2 Estimate and plan** | M6, M9, M10 (patterns P01–P09, P12), Markdown output | AC-14–AC-18, AC-20, AC-21 |
| **0.3 Simulate** | M11, remaining patterns, HTML, GitHub Action, demo | AC-13, AC-19, AC-22–AC-31, AC-40 |
| **1.0** | M8, M12–M15 complete | Full release gate in 10 §7 |

A requirement is delivered in the release that contains its milestone; the traceability matrix in 14 §2 maps both.

## 4. Definition of done (per requirement)
Implemented; each applicable verification layer has a passing test citing the requirement identifier; documentation generated from program data describes it; errors are documented with tests; if user-visible, it appears in the acceptance scenarios.

## 5. Quality gates on every change
Formatting, lint with warnings as errors, strict type check, unit and property tests, rule and error registry consistency, claims check, and a fresh-install check of the documented commands.

## 6. Risk register
| Risk | Effect | Mitigation |
|---|---|---|
| Probe cross-product too large | Incomplete catalogue | Prioritise shapes by real-world frequency; unprobed means `UNKNOWN`, so gaps are safe; coverage manifest makes them visible |
| Harness defect poisons the catalogue | Confidently wrong evidence | L0 known answers; two independent signals per observation; `contested` records |
| Verdict model flawed | Rework across rules | Vertical slice (M3) and re-audit before breadth |
| Parser binding licence incompatible | Distribution blocked | Decision D-01 in M0 |
| Parser grammar differs from target | False syntax errors or misses | 05 §3.7; supported versions never exceed the parser |
| Existing tools close the gap | Lost differentiation | Related-work recheck at the release gate; the proof and exact-match claims are the core |
| Server behaviour changes between minor releases | Stale catalogue | Pinned versions, drift check, provenance, re-probe command |
| Probe configuration differs from users' | Different behaviour | Configuration recorded; user can re-probe; evidence shows configuration |
| Container runtime unavailable on a reviewer's machine | Server layers skipped | Offline analysis uses shipped catalogue; recorded demo output; clear skip reporting |
| Scope too wide | Unfinished features | Priority order MUST then SHOULD then COULD; milestones deliver value incrementally |
| Estimates inaccurate on unusual hardware | Misleading numbers | Labelled with band; calibration command; never used for verdicts |
| Plan verification slow on large data | Long runs | Configurable sizes, progress reporting, caching of scratch images |
| Parser binding availability on a platform | Install failure | Prebuilt wheels, container image fallback, `doctor` diagnostics |
| Safety interlock bypass by misuse | Writes to wrong server | Token-based design, negative tests, refusal rules, explicit confirmation |

## 7. Suggested order for a small team
- **Knowledge track:** M2 → M3 → M3b (then extended continuously to cover more shapes and versions).
- **Analysis track:** M1 → M4 → M5 → M7 → M8.
- **Fix-and-prove track (starts once M3 exists):** M9 → M10 → M11.
- **Surface track:** M6 → M12 → M13 → M14.
- **Assurance track (continuous from M2):** server test fixtures, rule tests, claims registry, mutation runs.
