# 05 · Architecture

## 1. Technology stack
| Concern | Choice | Reason / caveat |
|---|---|---|
| Language | Python 3.12 or newer, fully type-annotated, checked in strict mode | Best ecosystem for database tooling, orchestration and reporting |
| SQL parsing | PostgreSQL's parser library (libpg_query) through a Python binding | Exact syntax coverage and AST; no hand-written grammar. **Caveats:** the library embodies the grammar of *one* PostgreSQL major version, not of each target version (see §3.7); the binding's licence must be compatible with ours (decision D-01 in [16-design-decisions](16-design-decisions.md)) |
| Database driver | `psycopg` 3 | Modern, pipeline and server-side features |
| Containers | Docker or Podman through its API; official PostgreSQL images pinned by tag and digest | Disposable servers for probing, simulation, verification |
| Data generation | Own type-aware seeded generator | Deterministic, consistent foreign keys, controllable distributions |
| Workload driver | Own asynchronous driver on `asyncio` and `psycopg` | Accurate latency measurement with many sessions |
| CLI | `typer` | Typed commands, generated help; imports are lazy to meet start-up targets |
| Reports | `jinja2` templates; charts rendered as inline SVG by the tool | Self-contained offline HTML |
| Configuration | TOML via the standard library, validated with `pydantic` | Typed, explicit errors |
| Catalogue storage | Two tiers: a compact **lookup tier** shipped with the tool, and a **raw evidence archive** fetched on demand; both are compressed JSON Lines with a content hash per record and a manifest | Diffable, streamable, versioned; keeps the package small (§3.6) |
| Testing | `pytest`, `hypothesis`, container fixtures | Standard; supports shrinking |
| Quality | `ruff`, `mypy --strict`, `coverage`, `mutmut` (Linux CI only) | Static checks, coverage, mutation testing |
| Packaging | One installable package plus a container image | Easy to adopt |

## 2. Component overview

```
 migration files ─▶ adapters ─▶ splitter ─▶ parser (AST) ─▶ classifier ─┐
 schema (live | dump | replay) ─▶ schema model ────────────────────────┤
 server settings, runner mode, table statistics ─▶ context ─────────────┤
                                                                        ▼
               catalogue ◀── probe harness                      rule engine ─▶ findings + verdicts
                  │  (disposable servers)                           │   │
                  └──────────────▶ evidence ────────────────────────┘   ├─▶ estimator
                                                                        ├─▶ planner ─▶ verifier (scratch server)
                                                                        ├─▶ simulator (scratch server + workload)
                                                                        └─▶ reporter (text, JSON, SARIF, Markdown, HTML)
```

| Component | Responsibility |
|---|---|
| `adapters` | Migration-tool layouts (file naming, up/down sections, per-file transaction annotations), offline-SQL readers, GitHub Action wrapper |
| `splitter` | Statement boundaries, dollar quotes, comments, `COPY` data, `psql` meta-commands |
| `parser` | Wraps the PostgreSQL parser; produces typed statement objects; reports syntax errors with positions |
| `classifier` | Maps each statement to a **shape key** and extracts its **factor vector** (§3.2) |
| `schema` | In-memory model of tables, columns, types, constraints, indexes, partitions, triggers, sequences, extensions; builders for live connection, dump files and replay (§7) |
| `context` | Bundles schema, statistics, server settings, runner mode and policy for one analysis |
| `catalogue` | Loads and queries observations by version, shape and factor vector; evidence references |
| `probe` | Probe templates, harness, observation methods (§3.3), self-tests (§3.4), coverage manifest |
| `rules` | Rule definitions: trigger shapes, conditions on context, severity, remedy, evidence queries |
| `verdict` | Computes statement and migration verdicts from rule outputs (§4) |
| `estimator` | Work-unit scaling models from the catalogue, statistics, calibration, error bands, queue model |
| `planner` | Pattern library and plan generation; backfill and retry wrappers |
| `verifier` | Executes plans and originals on scratch servers; compares schemas and data; checks budgets |
| `simulator` | Scratch server orchestration, data generation, workload driver, timeline capture |
| `policy` | Configuration, directives, baselines, exceptions |
| `report` | Renderers for each output format; self-contained HTML |
| `errors` | The error-code registry ([15-error-catalogue](15-error-catalogue.md)) as data |
| `cli` | Commands, options, exit codes |

Dependencies point one way along this order: `adapters/splitter/parser/classifier` → `schema/context` → `catalogue/probe` → `rules/verdict` → `estimator` → `planner/verifier/simulator` → `policy` → `report` → `cli`. A lint gate enforces it.

## 3. How the knowledge is obtained: the probe method

### 3.1 Principle
The catalogue is a table of *observed facts* keyed by `(server major version, shape key, factor vector)`. A lookup is an **exact match**. There is no extrapolation across factors: a combination that was not probed is `UNKNOWN`. Only sizes are interpolated, and only for durations.

### 3.2 Shapes and factors
- A **shape** is a statement kind plus the options that change its behaviour (for example `alter_table.alter_column_type` or `create_index.concurrent`). Shape keys are stable identifiers.
- Each shape declares its **relevant factors**: the table and statement properties that can change the outcome (for `alter_column_type`: source type, target type, `USING` present, column indexed, constraint on the column, table partitioned, and so on).
- The probe templates expand the **full cross-product of the relevant factors' values**. Factors declared *irrelevant* (for example "table has a comment") are not swept.
- A declaration of irrelevance is a hypothesis. It is tested by randomised differential testing (verification plan L3): schemas are generated with irrelevant factors varying, and any observed dependence invalidates the declaration, turns the affected lookups into `UNKNOWN` until the template is fixed, and is recorded.
- The **coverage manifest** lists every `(version, shape, factor vector)` that was probed. It is generated, shipped, and shown by `lockwise catalogue show --coverage`.

### 3.3 Observation methods
Each observation records *how* it was made; methods have different strength.

| Question | Method | Strength |
|---|---|---|
| Locks held by a transactional statement | The same session reads the lock view before commit (own backend, fast-path locks included) | Exact |
| Locks of statements that cannot run in a transaction block (`CONCURRENTLY` forms, `VACUUM`) | A second session samples the lock view at a fixed short interval during execution, and **continuous conflict probes** run throughout: a writer and a reader session on the target table, each recording any wait | Sampled; the record is flagged `sampled`. Sampled lock evidence supports `SAFE` only together with a conflict probe covering the statement's whole duration |
| What each lock blocks | A competing session with a short lock timeout attempts each class of ordinary traffic (read, insert, update, delete, row lock, DDL) while the lock is held | Behavioural |
| Rewrite of table, indexes, toast | Physical file identifier (`pg_relation_filenode`) of the table, each index and the toast relation, before and after | Exact |
| Scan under lock | Scan counters (sequential and index scans) and heap-block read counters of the relation, read after the statement; timing across sizes only as corroboration | Exact for counted scans; stats flushing is forced or awaited |
| Duration | Wall clock at several sizes, median of repeated runs, plus the calibration work-units measured on the same machine (§3.5) | Measured, noisy |
| WAL volume | Difference in WAL position around the statement | Exact |
| Index validity | Index validity and readiness flags after the statement, including after a forced failure | Exact |
| Failure behaviour | Error code and message; also whether the statement is allowed inside a transaction block | Exact |
| Lock conflict table | All pairs of lock modes, two sessions each | Behavioural |

### 3.4 Validating the harness itself
The harness is shared code, so a harness defect would make the catalogue and the tests that read it agree on a wrong answer. Therefore:
- A **known-answer suite** (verification layer L0) runs the harness against cases whose outcome is certain by construction (a statement that is known to rewrite, one known not to, one known to hold a given lock) and fails if the harness disagrees.
- Rewrite, scan and lock detection are each cross-checked against a second, independent signal (for example, rewrite by file identifier *and* by file size or WAL volume; blocking by lock view *and* by competing session).
- Disagreement between two signals makes the record `contested` and unusable as evidence until resolved.

### 3.5 Durations and hardware
Raw timings are machine-specific. Each duration is stored as **work units**: measured time divided by the time of a fixed calibration micro-benchmark set run on the same machine in the same session. `lockwise calibrate` runs that set on the user's machine; time = work units × local factor. Models are fitted on bytes processed (heap, index, toast), not just row counts, with at least three sizes per case. Beyond the largest probed size the band widens (extrapolation penalty).

### 3.6 Records, identifiers and distribution
- A record has: a stable identifier `CAT-<major>-<FAMILY>-<NNNN>` (assigned once, never reused; `NNNN` is the sequence within a family and major version), the key `(version, shape, factor vector)`, server version string, behavioural settings (§7.3), hardware description, template version, observation methods, measurements, reproduction command, and a content hash.
- The **identifier is stable; the hash changes** when the observation changes. `verify-catalogue` reports a drift when re-probing yields a different hash for the same identifier.
- **Lookup tier** (shipped): keys, outcomes, scaling fits, settings, provenance, reproduction command. Target ≤ 5 MiB compressed per version. **Evidence archive** (on demand, hash-verified): raw samples and timing series; `explain` works from the lookup tier and fetches the archive only with `--raw`.
- **Version tiers.** Tier 1: every major version that is community-supported at release time. Tier 2: older majors down to 12, catalogued once and frozen at their final minor release; marked `frozen` in reports. Behaviour is keyed by major version; the exact minor version is provenance, and drift across minors is detected by `verify-catalogue`.

### 3.7 Parser version
The parser library implements one major version's grammar. For a target version older than the parser's, a statement may parse yet be a syntax error on the target (new syntax). For a target newer than the parser's, valid new syntax may fail to parse. Both are handled by evidence: a probe records "syntax error on version N" for new syntax, and an unparseable statement on a newer target yields a parse diagnostic that says the tool's parser predates the target. The tool's supported-version list never exceeds what the parser binding can parse.

## 4. Verdict and severity model

### 4.1 Definitions
- **Ordinary traffic** = reads and ordinary writes, which take `ACCESS SHARE`, `ROW SHARE` and `ROW EXCLUSIVE`.
- A **traffic-blocking lock** is any lock mode that conflicts with at least one of those: `SHARE` (blocks writes), `SHARE ROW EXCLUSIVE`, `EXCLUSIVE`, `ACCESS EXCLUSIVE` (blocks reads too). `SHARE UPDATE EXCLUSIVE` does not block ordinary traffic.
- **Hold class** (from the catalogue's scaling fit): `CONSTANT` (hold time independent of data size across probed sizes), `SIZE_DEPENDENT` (grows with size), or `FAILS` (the statement errors).
- Hold is measured to the **end of the transaction** when the migration runs in a transaction (§6).

### 4.2 Statement verdict
Evaluated in this order:
1. **Unresolved context.** For every context factor that is unresolved (missing table size, unknown setting, unresolved variable, no schema), evaluate every possible value. If the outcomes agree, that verdict stands. If they differ, the verdict is `UNKNOWN` and the report states the **worst case** (for example "`UNKNOWN`, worst case `UNSAFE` if the table is non-empty"). Missing context never *lowers* a verdict; it only prevents `SAFE`.
2. **`UNSAFE`**: the statement holds a traffic-blocking lock with hold class `SIZE_DEPENDENT` on a table not known to be small (policy `small_table_rows`), or is certain to fail in the given context. The hazard is inherent to the statement; only changing the statement removes it.
3. **`RISKY`**: the statement holds a traffic-blocking lock with hold class `CONSTANT` and its lock acquisition could queue behind other sessions (table is `busy` or `unclassified`, and the effective `lock_timeout` is absent or above the policy bound); or it has another hazard that procedure, not rewriting, removes (for example leaving an invalid index on failure). A timeout, retry or ordering fix addresses it.
4. **`SAFE`**: positive evidence that no traffic-blocking lock has hold class `SIZE_DEPENDENT` or `FAILS`, every traffic-blocking lock has class `CONSTANT`, and lock waiting is bounded (effective `lock_timeout` within the policy bound, or the table is explicitly classed `quiet`).
5. Anything else is `UNKNOWN`.

**Estimates never lower a verdict.** They may raise one: an estimated hold above the policy limit for the table class turns `SAFE` into `RISKY` with a finding that labels the number as an estimate.

### 4.3 Migration verdict
The worst statement verdict in the order `UNSAFE` > `RISKY` > `UNKNOWN` > `SAFE`. The report also carries counts per verdict and `contains_unknown`, so a migration reported `RISKY` still shows that some statements are unknown.

### 4.4 Severity
Severity belongs to a **finding**, is assigned by its rule (07), and is adjustable by policy. It is used for `--fail-on`. Verdict is computed by §4.2, never derived from severities, and severity changes never change a verdict. Two consistency invariants are tested as properties: (1) a statement with verdict `UNSAFE` or `RISKY` has at least one finding at `DANGER` or above under default policy; (2) findings from hygiene and informational rules never change a verdict.

## 5. Rule evaluation
For each statement: classify to a shape and factor vector; look up catalogue records for the target version; evaluate rules (pure functions from (statement, context, catalogue) to findings); compute the verdict (§4); attach evidence. Rules are independently testable. Every finding cites evidence of one of two kinds:
- **Observed evidence**: a catalogue entry. Required for any claim about locks, rewrites, scans, WAL, duration, blocking or failure.
- **Structural evidence**: a deterministic property of the statement or context (for example "no `IF NOT EXISTS`", "column dropped"), citing the rule's documented basis and its test. It can never support a physical claim.

## 6. Transaction and queue model
The analyser walks statements in order, tracking `(relation, lock mode)` held and since when, using hold classes and, for reporting, estimator output. Whether the file runs in a transaction comes from the **runner mode** (configuration, migration-tool adapter annotations, or option); if unknown, per-file transaction behaviour is unresolved and the affected conclusions are `UNKNOWN` with a worst case. A statement that must wait for a conflicting lock is flagged with the queue hazard: sessions arriving behind it wait too. The estimator's queue model is Little's law: expected waiting sessions ≈ arrival rate × wait time on the table, compared with the connection-pool size when given; it is labelled a model.

## 7. Schema context

### 7.1 Sources
Live read-only connection, schema-only dump, replay of earlier migrations, or none (precedence in that order; inline directives override any source for the named table).

### 7.2 Replay modes
- **Static replay** (default, offline): a model builder interprets DDL from the parsed statements. Limited to analysable statements; anything it cannot interpret (dynamic SQL, unsupported statements, extension objects) marks affected objects *unknown*.
- **Container replay** (`--replay container`): the earlier migrations are executed on a disposable container and the schema is introspected exactly as for a live connection. High fidelity; requires a container runtime; migrations needing extensions absent from the image make the replay fail, reported and degraded to static replay.

### 7.3 Server settings
Some settings change *behaviour*, not just speed (for example the session time zone decides whether `timestamp`↔`timestamptz` rewrites; `wal_level` changes WAL volume). The catalogue lists the **behavioural settings** its records depend on. The context carries their values (from a live connection, configuration or `--setting name=value`); a statement whose outcome depends on an unset behavioural setting is `UNKNOWN` with a worst case. Performance settings (memory, parallelism) affect only estimates.

## 8. Plan generation and verification
- **Pattern library.** Each pattern is a declarative description: the risky shape it replaces, preconditions, ordered steps with SQL templates, transaction mode and timeouts, checks between steps, rollback steps, the evidence each step relies on, manual (application) steps, and its **allowed differences**.
- **Generation.** The planner instantiates a pattern with the statement's identifiers, quoted by the server's rules, and optionally adds a backfill and retry wrappers.
- **Verification.** On a scratch server: set up schema and data; run the original on one copy and the plan on another; compare logical schemas through catalog queries under the **equivalence relation** (09 §Conventions) with the pattern's allowed differences; compare data by checksums; check each step's observed locks against its budget; run a **concurrent-write test** (a workload modifies rows while the plan, including its backfill, runs; final equality is checked); re-run the plan for idempotence; test rollbacks; inject failures. Only a plan that passes everything is labelled verified.

## 9. Simulation
The simulator creates a scratch server of the target version with the schema and synthetic data, starts the workload driver, waits for steady state, runs the migration while sampling wait-event and lock views at a fixed interval, and stops after steady state returns. The driver records each operation's start, end and outcome, from which latency percentiles and a blocked-session timeline are computed; the report overlays migration statements on the timeline. Simulation measures the *mechanism* (what blocks, how it propagates) on synthetic data, not production latency.

## 10. Safety design
- A **target classifier** refuses any connection the tool did not create unless the user passes the explicit flag, confirms the database name, and the server passes checks (not a replica, scratch marker present, no unrelated clients connected).
- All writing code paths take a `Disposable` token that only the container manager or a passed interlock can create.
- Collectors run inside read-only transactions with a statement allow-list and short timeouts.
- **Migration SQL is untrusted input** (it may come from a pull request). Static analysis never executes it. Execution happens only in containers with no outbound network, resource caps, no host mounts beyond a temporary workspace, and loopback-only exposure.
- Credentials are never accepted as command-line values (06 §1).

## 11. Concurrency and determinism
Analysis is single-process and deterministic; all output is sorted by stable keys. Probing and simulation use bounded concurrency and fixed seeds. Determinism covers analysis, planning, generated data and workload *schedules*; measured timings vary and are reported with their variation.

## 12. Extensibility
Rules, patterns and probe templates are declarative where possible, with a plugin interface for the rest. User catalogue layers override shipped entries only when explicitly enabled and are marked in the evidence.
