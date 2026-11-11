# 14 · Acceptance criteria

Each scenario is executable. "Check" lines are asserted by tests against real servers unless stated otherwise. Version-specific expectations come from the catalogue's evidence records.

## 1. Scenarios

### Analysis
| ID | Scenario | Check |
|---|---|---|
| AC-01 | `lockwise check` on `ALTER TABLE t ALTER COLUMN a TYPE bigint` with `a integer` on a populated table, target 16 | Verdict `UNSAFE`; exclusive lock for the whole statement; table and indexes rewritten; evidence cited; observed behaviour on the server matches |
| AC-02 | `ALTER TABLE p DETACH PARTITION c CONCURRENTLY` on target 13 (unsupported syntax: parse diagnostic or `UNKNOWN` naming the version) versus target 16 | The two versions give different, evidence-cited results; `catalogue diff 13 16` lists the difference. (The case is re-chosen at M3b if the catalogue shows a better cross-version difference; the criterion is that at least one real behavioural difference between two supported versions is reported with each side's evidence.) |
| AC-03 | `ALTER TABLE t ADD COLUMN c double precision DEFAULT random()` | Rewrite on every version; `BLOCK` |
| AC-04 | `ALTER TABLE t ALTER COLUMN b SET NOT NULL` without a prior validated check | Scan under exclusive lock reported; remedy is the three-step plan |
| AC-05 | `ADD CONSTRAINT … CHECK …` without `NOT VALID` | Scan under lock; `NOT VALID` variant reported as brief lock |
| AC-06 | `ADD FOREIGN KEY … REFERENCES …` with and without `NOT VALID` | Locks on both tables reported; validation under weaker lock for the second step |
| AC-07 | `CREATE INDEX` without `CONCURRENTLY` | Share lock blocks writes; `CONCURRENTLY` suggested; `CONCURRENTLY` inside a transaction reported as a failure |
| AC-08 | A statement shape outside the support matrix | Verdict `UNKNOWN` naming the shape; exit code 2 unless `--allow-unknown` |
| AC-09 | A `DO` block with dynamic SQL | `UNKNOWN`; adding a hint directive changes the result as the hint states |
| AC-10 | Any migration with no schema context | Context-dependent rules return `UNKNOWN` and name the missing information; no `SAFE` appears for them |
| AC-10a | A statement whose outcome differs across the possible values of a missing factor, versus one whose outcome is the same for all values | First: `UNKNOWN` with a stated worst case. Second: the shared verdict, with no `UNKNOWN` |
| AC-10b | A combination of factors not in the coverage manifest | `UNKNOWN` naming the unprobed factor vector; never an interpolated answer |
| AC-10c | Verdict property: change a rule's severity through policy | Verdict unchanged; only `--fail-on` outcome changes |
| AC-10d | `ALTER COLUMN TYPE` `timestamp`→`timestamptz` without the time-zone setting, then with it | `UNKNOWN` with worst case first; then the evidence-based verdict |
| AC-10e | The same file under `--runner single-transaction`, `per-statement`, and unspecified | Cumulative-lock conclusions differ in the first two; `UNKNOWN` with worst case for the third |

### Transactions and queueing
| ID | Scenario | Check |
|---|---|---|
| AC-11 | A migration file with three strong-lock statements in one transaction | Cumulative lock hold reported; split advice |
| AC-12 | A traffic-blocking-lock statement on a busy table without a lock timeout | Queue hazard reported with preconditions; with `SET LOCAL lock_timeout` the finding downgrades according to the rule; a `SHARE UPDATE EXCLUSIVE` statement (e.g. `VALIDATE CONSTRAINT`) raises no queue hazard |
| AC-13 | Simulation: a blocker holds a lock; the migration's `ALTER` waits; a workload sends queries | Timeline shows the queue forming behind the waiting statement; observed blocking matches the prediction |

### Estimates
| ID | Scenario | Check |
|---|---|---|
| AC-14 | Estimates with a statistics file | Every estimate is labelled, shows its band, and lists assumptions; measured runs on the calibration corpus fall inside the band at the stated proportion |
| AC-15 | `lockwise calibrate` then re-estimate | Estimates rescale; band recorded |

### Plans
| ID | Scenario | Check |
|---|---|---|
| AC-16 | `lockwise plan` for AC-01 with `--verify` | Expand/contract plan generated, executed on a scratch server, final schema and data equal to the original's, each step within its lock budget; marked verified |
| AC-17 | `plan` for AC-04 | Three-step plan verified; the final `SET NOT NULL` step does not scan on versions where evidence shows it skips |
| AC-18 | `plan` for AC-05, AC-06, AC-07 | Verified `NOT VALID`/`VALIDATE` and concurrent-index plans with retry wrappers |
| AC-19 | `backfill` for a 1,000,000-row update | Batched, resumable, idempotent; interrupted and resumed mid-way with correct result; progress shown; no lock held beyond a batch |
| AC-20 | A plan modified to be wrong (a deliberately mutated step) | Verification fails; the plan is shown as unverified with the reason; exit code 5 |
| AC-20a | A plan whose backfill omits writes that arrive during the run (dual-write trigger removed) | The concurrent-write test fails and the plan is not presented as verified |
| AC-21 | A pattern with an application-side step | Listed as manual with its confirming check; never assumed done |

### Simulation
| ID | Scenario | Check |
|---|---|---|
| AC-22 | `simulate` the original migration of AC-01 on 1,000,000 rows under a mixed workload | Report shows a stall of the predicted magnitude, latency percentiles, errors, and migration duration |
| AC-23 | `simulate` the verified plan of AC-16 | Report shows latency staying inside budget; before/after comparison |
| AC-24 | Interrupt a simulation at a random point | All containers, networks and volumes are removed |
| AC-25 | Same seed twice | Same synthetic data and workload sequence; summary statistics agree within stated tolerance |

### Policy and workflow
| ID | Scenario | Check |
|---|---|---|
| AC-26 | Exception or directive without a reason | Loading fails with `LW-C002` |
| AC-27 | `--base main` in a repository where one migration changed | Only that migration is analysed |
| AC-28 | Baseline created, then a new finding introduced, and an old statement shifted by added lines | Only the new finding is reported; the shifted one stays baselined (fingerprint, FR-G09) |
| AC-28a | `--base main` where a changed migration depends on an unchanged earlier one | Context is built from the earlier migration; only the changed file is reported |
| AC-29 | `--format sarif` and `--format markdown` | SARIF validates; Markdown renders a table and evidence links |
| AC-30 | HTML report opened offline | No external requests; keyboard navigable |
| AC-31 | GitHub Action on a sample pull request | Comment posted; check status follows the threshold |

### Catalogue
| ID | Scenario | Check |
|---|---|---|
| AC-32 | `explain CAT-…` | Shows the observation, the server version, configuration, hardware description and the reproduction command; running it reproduces the record |
| AC-33 | `verify-catalogue` against a local server | Reports no drift on a matching version; reports drift if an entry is altered |
| AC-34 | `catalogue diff 12 16` | Lists behavioural differences with evidence |
| AC-35 | Requesting a version without a catalogue | Error `LW-E004` listing available versions |
| AC-35a | Harness known-answer suite with a deliberately broken rewrite detector | The suite fails (L0 detects a faulty harness) |
| AC-35b | A record whose two signals disagree | Marked `contested`; not cited as evidence; verdict `UNKNOWN` for that key |

### Safety
| ID | Scenario | Check |
|---|---|---|
| AC-36 | `simulate` against a user connection without the interlock flag | Refused |
| AC-37 | With the flag but a replica, or a database without the scratch marker, or a wrong confirmation name | Refused in each case with the reason |
| AC-38 | `stats collect` against a server while a write is attempted through the collector's session | The write is rejected by the read-only transaction |
| AC-39 | Search of all outputs for the connection password | Not present |
| AC-39a | A password passed in a URL option | Refused with `LW-C005` |
| AC-39b | A migration containing a statement that attempts a network call from the server, executed in verification | The container has no outbound network; the attempt fails and is reported |

### Demonstration
| ID | Scenario | Check |
|---|---|---|
| AC-40 | `lockwise demo up && lockwise demo run && lockwise demo down` | The walk-through shows the risky migration, its predicted lock, the measured stall, the verified plan and its measured improvement; everything is cleaned up |

## 2. Requirement-to-verification matrix
(Releases are defined in 13 §3.)

| Requirement group | Verified by |
|---|---|
| FR-A (input) | Parser and splitter corpus, fuzzing, AC-08–AC-10, AC-27 |
| FR-B (catalogue) | Catalogue reproduction (L2), conflict-table probing (L4), AC-32–AC-35 |
| FR-C (analysis) | Prediction against the server (L3), rule tests, AC-01–AC-12 |
| FR-D (estimation) | Estimator accuracy corpus (L6), AC-14–AC-15 |
| FR-E (simulation) | Simulation scenarios (L7), AC-13, AC-22–AC-25 |
| FR-F (plans) | Plan verification (L5), AC-16–AC-21 |
| FR-G (policy, workflow) | Interface tests, AC-26–AC-31 |
| FR-H (safety) | Safety tests (L8), AC-36–AC-39 |
| FR-I (demo, docs) | Demo run, claims registry, AC-40 |
| NFR-C (correctness) | L3, L4, L5, L9, L10 |
| NFR-S (safety) | L8 |
| NFR-R (reliability) | Fuzzing, cleanup tests, AC-24 |
| NFR-P (performance) | Benchmarks in the test suite |
| NFR-X (portability) | Cross-platform CI, multi-version runs |
| NFR-U, NFR-D (usability, documentation) | Interface tests, claims registry |
| NFR-M (maintainability) | Lint, typing and dependency-direction gates |

## 3. Release acceptance
All MUST requirements verified, every scenario passing, the release gate in the verification plan satisfied, and a reviewer who has not seen the project able to reproduce AC-01, AC-02, AC-16 and AC-22/AC-23 from the README in under ten minutes using the demo environment.
