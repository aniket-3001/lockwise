# 02 · Functional requirements

Priority: **M** = MUST, **S** = SHOULD, **C** = COULD.

## A. Input

| ID | P | Requirement |
|---|---|---|
| FR-A01 | M | Analyse migrations from SQL files, from a directory of files in order, and from standard input. |
| FR-A02 | M | Parse with PostgreSQL's own parser so that every syntactically valid statement is recognised. Report syntax errors with line and column. |
| FR-A03 | M | Split multi-statement input correctly, including dollar-quoted bodies, string literals, comments, and `COPY … FROM stdin` data blocks. |
| FR-A04 | M | Recognise migration-file layouts: plain ordered files, and the up/down section conventions used by common migration tools. Down sections are analysed only on request. |
| FR-A05 | S | Provide adapters that read SQL exported by common migration frameworks (offline SQL output modes). |
| FR-A06 | M | Select the target server version by option, configuration file or connection, and refuse (`LW-E004`) to analyse for a version that has no catalogue or that the parser cannot handle (`LW-E006`). Frozen-tier versions are marked in reports. |
| FR-A07 | M | Build schema context from, in order of preference: a live read-only connection, a schema-only dump file, or by replaying earlier migrations in the same set. Analysis without context is allowed and reports `UNKNOWN` wherever the answer depends on the missing information. |
| FR-A08 | M | Accept table statistics (row counts, sizes, index sizes, traffic class) from a JSON file or from a collector command; default to unknown. |
| FR-A09 | M | Recognise `psql` meta-commands (such as variable setting and file inclusion), report them, and resolve inclusions where the path is local; unresolved ones make the affected statements `UNKNOWN`. |
| FR-A10 | M | Treat dynamic SQL (`DO` blocks, `EXECUTE`, function bodies that build statements) as opaque, report it as `UNKNOWN`, and allow a user-written hint to describe its effect. A hint is an assertion by the user, not evidence: it is labelled as such, may state at most the lock mode, rewrite and scan facts, and can never produce `SAFE`. |
| FR-A11 | M | Determine the **runner mode** (whether each file runs in a single transaction, per-statement autocommit, or as annotated) from configuration, a migration-tool adapter, or an option. If unknown, transaction-dependent conclusions are `UNKNOWN` with a stated worst case. |
| FR-A12 | M | Accept **behavioural server settings** (those that change outcomes, such as session time zone) from a live connection, configuration, or `--setting name=value`; a statement that depends on an unset behavioural setting is `UNKNOWN` with a worst case. |
| FR-A13 | M | Support `--replay static` (offline, interprets DDL) and `--replay container` (executes earlier migrations on a disposable container and introspects). In diff mode, context is built from all earlier migrations; only changed files are reported. |

## B. Behaviour catalogue

| ID | P | Requirement |
|---|---|---|
| FR-B01 | M | A probe harness runs templated statements against disposable servers of each supported major version and records observations. |
| FR-B02 | M | Observations per probe: locks held per relation (mode, relation kind, when acquired), whether the table or any of its indexes or toast relation was rewritten, whether a full scan occurred under lock, duration at each of several data sizes, WAL volume, resulting index validity, whether the statement can run in a transaction, and the error behaviour. |
| FR-B03 | M | Each statement shape declares its **relevant factors**, and probe templates expand their full cross-product (column type, default kind, nullability, indexed, partitioned, inherited, foreign keys, triggers, generated columns, identity, toast storage, unlogged or temporary, and so on). Irrelevance declarations are tested by randomised differential testing. |
| FR-B04 | M | Build a **type-change matrix**: for every castable pair of built-in types and for type-modifier changes, record whether an in-place change is possible, a rewrite is required, or a scan is required, with and without a `USING` clause. Classification is size-independent and probed at one small size; durations are fitted only for representative pairs. |
| FR-B10 | M | Lookups are **exact-match** on version, shape and factor vector; unprobed combinations are `UNKNOWN`. A **coverage manifest** of every probed key is generated and shipped; `catalogue show --coverage` displays it. |
| FR-B11 | M | The probe harness is validated by a known-answer suite, and each observation records its method and is backed by two independent signals; records whose signals disagree are `contested` and not used as evidence. |
| FR-B12 | M | Durations are stored as work units relative to a calibration micro-benchmark set, so they can be rescaled to any machine. |
| FR-B05 | M | The catalogue is stored as versioned, content-hashed records with stable identifiers `CAT-<major>-<FAMILY>-<NNNN>` and provenance: server version string, behavioural settings, hardware description, probe template version, observation methods. It has a shipped lookup tier and an on-demand, hash-verified evidence archive. |
| FR-B06 | M | The catalogue ships with the tool and is used offline by default. `lockwise probe` regenerates it; `lockwise catalogue diff <A> <B>` lists behavioural differences between two server versions. |
| FR-B07 | M | `lockwise verify-catalogue` re-runs a sample of probes against a local server and reports entries whose behaviour has changed. |
| FR-B08 | M | Every rule and every finding cites catalogue entries; `lockwise explain <rule-or-entry>` shows the evidence and the command that reproduces it. |
| FR-B09 | S | Probes can be extended by users with their own templates and stored in a user catalogue layered over the shipped one. |

## C. Static analysis

| ID | P | Requirement |
|---|---|---|
| FR-C01 | M | Classify each statement against the [support matrix](08-statement-support-matrix.md); anything outside it is `UNKNOWN`. |
| FR-C02 | M | Determine the lock modes each statement takes on each affected relation, including referenced tables for foreign keys, parents and children for partitions and inheritance, indexes, and sequences, using the catalogue and the schema context. |
| FR-C03 | M | Determine which concurrent operations are blocked by each lock, using the server's lock conflict table. |
| FR-C04 | M | Determine whether a statement rewrites a table or its indexes, or scans a table while holding a lock, using the catalogue and the schema context (for example column types, defaults, existing constraints). |
| FR-C05 | M | **Transaction analysis.** Track locks accumulated until commit across a transaction; list statements that cannot run in a transaction; use the runner mode (FR-A11) to decide whether the file is one transaction; compute the cumulative lock hold class and time. |
| FR-C06 | M | **Timeout hygiene.** Check for lock, statement and idle-in-transaction timeouts, including `SET LOCAL`, and recommend values. |
| FR-C07 | M | **Lock-queue risk.** For each statement that must acquire a traffic-blocking lock (one that conflicts with ordinary reads or writes) on a table that is busy or unclassified, report the pile-up hazard and its preconditions. Locks that do not block ordinary traffic (such as `SHARE UPDATE EXCLUSIVE`) are not queue hazards. |
| FR-C08 | M | **Data statements.** Analyse `UPDATE`, `DELETE`, and `INSERT … SELECT` for full-table scope, missing predicates, row-lock volume, WAL volume, long-transaction effects, trigger and cascade amplification, and bloat. |
| FR-C09 | M | **Index analysis.** `CONCURRENTLY` usage, invalid index leftovers, uniqueness on large tables, redundant or duplicate indexes introduced, missing index on a new foreign-key column, indexes on partitioned tables. |
| FR-C10 | M | **Constraint analysis.** Validation modes, `NOT VALID` and `VALIDATE` pairing, check-to-not-null promotion, unique constraints via existing indexes, exclusion constraints, deferrable settings. |
| FR-C11 | M | **Partition and inheritance operations**, including attach and detach. |
| FR-C12 | S | **Replication and operations notes.** Replica identity, logical replication and DDL, WAL volume, standby query conflicts, extension and role changes, grants on busy tables. |
| FR-C13 | M | **Compatibility analysis.** Flag changes that break application versions running during rollout: renames, drops, added not-null columns without defaults, narrowed types, removed enum values, changed defaults, constraint changes that alter upsert targets. |
| FR-C14 | S | **Hygiene.** Rerun-safety (`IF [NOT] EXISTS`), non-deterministic data changes, lossy down migrations. |
| FR-C15 | M | **Verdicts.** Each statement and each migration is `SAFE`, `RISKY`, `UNSAFE` or `UNKNOWN` per the algorithm in [05 §4](05-architecture.md); `SAFE` requires positive observed evidence for the exact shape, factor vector and context; unresolved context gives `UNKNOWN` with a stated worst case; the migration verdict is the worst statement verdict and also reports `contains_unknown`. |
| FR-C16 | M | **Severity.** Findings carry a severity from the ordered set `INFO`, `WARN`, `DANGER`, `BLOCK`, assigned by the rule and adjustable by policy. Severity drives `--fail-on` only; it never changes a verdict. |

## D. Estimation

| ID | P | Requirement |
|---|---|---|
| FR-D01 | M | Estimate duration per statement from catalogue work-unit models fitted on bytes processed and the table statistics, as an interval with the assumptions listed. Estimates never lower a verdict; they can raise one (05 §4.2). |
| FR-D02 | M | Report **lock hold time** separately from **total time**. |
| FR-D03 | M | Estimate WAL volume and note replica-lag implications. |
| FR-D04 | S | `lockwise calibrate` measures the local machine against a fixed probe set and rescales estimates for that hardware. |
| FR-D05 | S | Given a workload profile (queries per second per table), estimate the sessions queued during a lock wait using Little's law (arrival rate × wait), compared with the connection-pool size when given; labelled as a model. |
| FR-D06 | M | All estimates are labelled as estimates and show their error band, derived from the calibration corpus. |

## E. Simulation

| ID | P | Requirement |
|---|---|---|
| FR-E01 | M | Orchestrate disposable servers using containers, or a user-provided scratch connection protected by the safety interlocks in section H. |
| FR-E02 | M | Reproduce the schema from the context and generate synthetic data of a requested size with type-aware values and consistent foreign keys. |
| FR-E03 | M | Generate workloads from a declarative file: readers, writers, mixed, long-running transactions, with rates and per-table patterns. |
| FR-E04 | M | Run the migration while the workload runs and record: lock wait events, blocked-session timeline, latency percentiles per operation class, errors (deadlocks, lock timeouts, failed statements), and migration duration. |
| FR-E05 | M | Produce a report with a timeline chart, a summary, and pass/fail against configured budgets. |
| FR-E06 | M | Generated data and workload schedules are reproducible given a seed and configuration; measured timings are reported with their variation. Containers are cleaned up on success, failure and interruption. |
| FR-E07 | S | Compare predicted behaviour with observed behaviour and report the prediction error. |
| FR-E08 | S | Run the same migration on several server versions and compare. |

## F. Safe plans

| ID | P | Requirement |
|---|---|---|
| FR-F01 | M | For each risky or unsafe statement with a known pattern, generate a multi-step plan as migration files and notes: transaction mode per step, timeouts, retry wrapper, checks between steps, and rollback steps. |
| FR-F02 | M | Provide the pattern library in the [safe-plan patterns](09-safe-plan-patterns.md) document. |
| FR-F03 | M | Generate **backfills**: batched, key-based, resumable, idempotent, throttled, with progress reporting and replica-lag awareness; produce maintenance hints (analyse, vacuum). |
| FR-F04 | M | Generate **retry wrappers** for lock-acquiring statements that use a short lock timeout and bounded retries with backoff, in SQL/`psql` and in shell. |
| FR-F05 | M | **Verify every generated plan** on a scratch server: the final logical schema equals the original migration's under the equivalence relation of [09](09-safe-plan-patterns.md) (with the pattern's declared allowed differences), data is preserved (checksums where applicable), a concurrent-write test shows the plan, including its backfill, loses no writes, each step's lock profile is within its budget, and re-running the plan is safe. |
| FR-F06 | M | If a plan cannot be verified, do not present it as safe; say why. |
| FR-F07 | M | Emit plans in the chosen migration layout. |
| FR-F08 | M | Each step carries an explanation and the catalogue evidence that justifies it. |
| FR-F09 | S | Allow users to add their own patterns in a declarative format, subject to the same verification. |

## G. Policy and workflow

| ID | P | Requirement |
|---|---|---|
| FR-G01 | M | A configuration file sets target version, severity thresholds, allowed lock modes per table class, required timeouts, forbidden statements (structured grammar, 06 §2), table classes (`busy`, `quiet`, and the default `unclassified`, which is treated as busy), statistics path, and exceptions. |
| FR-G02 | M | Inline directives suppress a rule for one statement and **must** include a reason. Configuration exceptions also require a reason and name the rule and the object. |
| FR-G03 | M | **Diff mode.** Analyse only migrations added or changed relative to a base reference in version control. |
| FR-G04 | M | Output formats: text, JSON (versioned), SARIF, Markdown for pull-request comments, and a self-contained HTML report. |
| FR-G05 | M | Exit codes distinguish clean, findings above threshold, unknown results, errors. |
| FR-G06 | M | Provide a GitHub Action, a pre-commit hook, and a documented sequence for other CI systems. |
| FR-G07 | S | **Custom rules** through a declarative file and a plugin interface, with access to the parsed statement and schema context. |
| FR-G08 | M | Provide `rules`, `explain`, `doctor` (environment check), `stats collect`, `calibrate`, `probe`, `verify-catalogue`, `catalogue diff`. |
| FR-G09 | S | A **baseline** file records accepted existing findings so only new ones are reported. A finding's fingerprint is a hash of (rule id, statement shape key, normalised statement text with literals and whitespace removed, object names), so it survives line shifts and reformatting but not a change in what the statement does. |

## H. Safety interlocks

| ID | P | Requirement |
|---|---|---|
| FR-H01 | M | Read-only collectors open sessions with read-only transactions, a short statement timeout and a short lock timeout. |
| FR-H02 | M | Anything that writes (simulation, plan verification, probing) targets only disposable containers by default. Use of a user-provided connection requires an explicit flag, a confirmation of the database name, and a check that the server is not a replica and that the database has the expected scratch marker. |
| FR-H03 | M | The tool never connects anywhere unless asked; analysis from the shipped catalogue is fully offline. |
| FR-H04 | M | Connection strings and passwords are never written to logs, reports or the catalogue; reports show hosts and database names only. |
| FR-H05 | M | Resource caps on containers (memory, disk, run time) are applied and reported. |
| FR-H06 | M | Passwords and secret-bearing connection strings are accepted only from environment variables, a service file or a password file, never as command-line values (`LW-C005`). |
| FR-H07 | M | Containers that execute migration SQL have no outbound network and no host mounts beyond a temporary workspace. |

## I. Demonstration and documentation

| ID | P | Requirement |
|---|---|---|
| FR-I01 | M | A demo environment started with one command provides a server, a sample schema with realistic sizes, a workload, a risky migration, and the generated safe plan, with a scripted walk-through that shows the measured stall before and after. |
| FR-I02 | M | The rule reference, support matrix and command reference are generated from the program's data. |
| FR-I03 | S | A browsable catalogue viewer (static pages) showing every entry and its evidence. |
