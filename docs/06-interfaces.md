# 06 · Interfaces

## 1. Command line

`lockwise <command> [arguments] [options]`

### Commands
| Command | Purpose | Requirements |
|---|---|---|
| `check PATH…` | Analyse migrations and report findings | FR-A, FR-C, FR-D, FR-G |
| `explain ID` | Show a rule, a shape or a catalogue entry (`CAT-…`) with its evidence; `--raw` fetches the raw archive | FR-B08 |
| `plan PATH` | Generate safe plans for risky statements (`--verify` to prove them) | FR-F |
| `backfill` | Generate a batched, resumable backfill for a table update | FR-F03 |
| `simulate PATH` | Run the migration under a synthetic workload on a scratch server | FR-E |
| `stats collect` | Collect table statistics and behavioural settings from a read-only connection into a file | FR-A08, FR-A12, FR-H01 |
| `calibrate` | Measure local hardware to scale estimates | FR-D04 |
| `probe` | Regenerate catalogue records on local containers | FR-B01 |
| `verify-catalogue` | Re-run a sample of probes and report drift | FR-B07 |
| `catalogue diff A B` | Behavioural differences between two server versions | FR-B06 |
| `catalogue show` | Browse entries; `--coverage` shows the coverage manifest; `--html` writes the static viewer | FR-B06, FR-B10, FR-I03 |
| `rules` | List rules with identifiers, severities and evidence | FR-G08 |
| `doctor` | Check environment: container runtime, parser version and supported range, permissions | FR-G08 |
| `demo up\|run\|down` | Start the demo environment, run the walk-through, clean up | FR-I01 |
| `baseline create` | Record accepted findings | FR-G09 |

### Common options
| Option | Meaning |
|---|---|
| `--pg <version>` | Target server major version (default from configuration) |
| `--config <file>` | Configuration file |
| `--schema <dump.sql\|live-url>` | Schema context source (live URLs must not carry a password; see Credentials) |
| `--replay <static\|container>` | How earlier migrations are replayed to build context (default `static`) |
| `--stats <file>` | Table statistics file |
| `--setting <name=value>` | Provide a behavioural server setting |
| `--runner <single-transaction\|per-statement\|annotated>` | How the migration runner executes files (default from configuration or adapter; otherwise unresolved) |
| `--layout <name>` | Force a migration-file layout |
| `--include-down` | Also analyse down sections |
| `--base <git-ref>` | Diff mode: report only migrations changed since the reference (context still built from all earlier ones) |
| `--format <text\|json\|sarif\|markdown\|html>` | Output format |
| `--out <file>` | Write the report to a file |
| `--fail-on <info\|warn\|danger\|block>` | Severity threshold for a failing exit code |
| `--allow-unknown` | Do not fail on `UNKNOWN` results |
| `--strict-input` | Treat unresolved variables and includes as errors |
| `--seed <n>` | Seed for data and workload generation |
| `--verbose`, `--color <auto\|always\|never>` | Diagnostics and colour |
| `--i-know-this-is-disposable <dbname>` | Interlock for using a provided scratch connection |

### Credentials
Passwords and secret-bearing URLs are **never** accepted as option values (`LW-C005`). Connections take the password from `PGPASSWORD`, a `~/.pgpass`-style or service file, or `--password-file <path>`. `--schema` and similar options accept passwordless URLs only.

### Exit codes and precedence
| Code | Meaning |
|---|---|
| 0 | No findings at or above the threshold, and no unresolved `UNKNOWN` unless allowed |
| 1 | Findings at or above the threshold |
| 2 | `UNKNOWN` results present and not allowed (and no finding at or above the threshold) |
| 3 | Usage, configuration or input error |
| 4 | Environment error (container runtime missing, connection failed, catalogue missing, interlock refused) |
| 5 | Verification failure (a generated plan did not verify; a simulation budget was exceeded when budgets are enforced) |
| 70 | Internal error (a defect) |

When several apply, the **highest-numbered error class wins**: 70 > 5 > 4 > 3; then, among results, 1 > 2 > 0. The report still lists everything.

### Example session
```
$ lockwise check migrations/0042_add_status.sql --pg 16 --stats stats.json
0042_add_status.sql
  [1] ALTER TABLE orders ALTER COLUMN status TYPE text
      verdict: UNSAFE   severity: BLOCK
      lock: ACCESS EXCLUSIVE on orders for the whole statement
      rewrite: table and 3 indexes rewritten            (evidence: CAT-16-TYPE-0412)
      estimate: lock held ≈ 4–9 min on 38 M rows        (estimate, ±35 %)
      blocks: all reads and writes on orders
      advice: use the expand/contract plan   →  lockwise plan 0042_add_status.sql --verify
  [2] CREATE INDEX idx_orders_status ON orders (status)
      verdict: UNSAFE   severity: BLOCK
      lock: SHARE on orders for the whole build, size-dependent   (evidence: CAT-16-IDX-0007)
      blocks: INSERT, UPDATE, DELETE on orders
      advice: CREATE INDEX CONCURRENTLY (cannot run inside a transaction block)
  [3] ALTER TABLE orders ADD CONSTRAINT orders_status_ck CHECK (status <> '') NOT VALID
      verdict: UNKNOWN  (worst case RISKY)
      reason: no lock_timeout set and table class unclassified, treated as busy
```
(Identifiers and numbers in the sample are placeholders for layout.)

## 2. Configuration file `lockwise.toml`
```toml
[target]
pg = "16"

[tables]
default_class = "unclassified"     # treated as busy; set "quiet" explicitly
[tables.busy]
match = ["public.orders", "public.events", "public.sessions"]
[tables.quiet]
match = ["public.audit_log"]

[runner]
mode = "single-transaction"        # or "per-statement", "annotated"

[settings]
timezone = "UTC"                   # behavioural settings, see 05 §7.3

[policy]
fail_on = "danger"
small_table_rows = 10000           # below this a size-dependent lock is not UNSAFE
required_lock_timeout_ms = 3000
required_statement_timeout_ms = 60000
max_lock_hold_ms_busy = 500
forbid = [
  { statement = "DROP DATABASE" },
  { statement = "TRUNCATE", where = "table_class=busy" },
]

[estimate]
stats = "stats.json"
calibration = "calibration.json"

[[exception]]
rule = "LW-IDX-003"
object = "public.audit_log"
reason = "table is append-only and read from a replica"
```
`forbid` entries are `{ statement = <statement kind>, where = <condition> }`; kinds are the statement families of [08](08-statement-support-matrix.md); conditions are `table_class=<class>` and `lock_mode>=<mode>`.

Every exception **must** have a non-empty reason or loading fails with `LW-C002`; an unknown rule fails with `LW-C003`.

## 3. Inline directives
```sql
-- lockwise: ignore LW-CON-002 reason="table is empty at this point; created in 0041"
ALTER TABLE ledger ADD CONSTRAINT ledger_amt CHECK (amount >= 0);

-- lockwise: table=public.orders class=busy rows=38000000
-- lockwise: hint effect="takes SHARE ROW EXCLUSIVE on orders; no rewrite" reason="function adds a trigger"
```
`ignore` and `hint` require a reason. `table` directives supply context where no statistics are available. A `hint` is an assertion by the user, labelled as such, and can never produce `SAFE` (FR-A10).

## 4. Statistics file
JSON with, per table: estimated rows, total bytes, heap bytes, index bytes, toast bytes, indexes (name, bytes, valid), foreign keys, partition info, and traffic class with approximate reads and writes per second. A top-level `settings` object carries behavioural server settings. A collector produces it; users may write it by hand. Absent values are *unresolved* and handled by the worst-case rules of 05 §4.2.

## 5. Reports

### JSON (versioned)
`schema`, `tool_version`, `target_pg` (with `frozen` flag), `catalogue` (version, hash, coverage-manifest hash), `inputs` (files, hashes), `context_sources`, `runner_mode`, `settings`, `statements[]` each with `shape`, `factors`, `verdict`, `worst_case`, `findings[]` (rule, severity, message, evidence ids with their kind `observed|structural`, remedy), `locks[]` (relation, mode, hold class, method `exact|sampled`), `rewrite`, `estimates[]` (value, band, assumptions), `plan_available`, and `summary` (counts per verdict, `contains_unknown`).

### SARIF
One result per finding with rule identifiers `LW-…`, a physical location (file, line, column), message, and evidence in `properties`.

### Markdown
A pull-request comment: summary table by migration, collapsible detail per statement, evidence links, and the verified-plan hint.

### HTML
A single self-contained file: summary, per-statement detail, lock timeline per relation, simulation charts (inline SVG), evidence appendix. No external requests.

### Simulation report
Adds: configuration, seed, versions, workload description, latency percentiles per operation class before/during/after, blocked-session timeline with migration statements overlaid, errors, pass/fail against budgets, and the variation between repeated measurements.

## 6. Integrations
- **GitHub Action:** inputs `paths`, `base`, `pg`, `config`, `stats`, `fail-on`; outputs `verdict`, `report-path`, `unsafe-count`. Posts a pull-request comment from the Markdown report. Migration SQL from pull requests is untrusted (RULE-27): the Action never executes it outside the isolated container.
- **Pre-commit hook:** runs `check` on staged migration files.
- **Other CI:** documented command sequence and exit-code table.
- **Migration tool adapters:** read layouts, per-file transaction annotations and the offline SQL output of common tools.

## 7. Library
A Python API exposes parsing, classification, analysis, estimation, planning and reporting as typed functions returning dataclasses, with no printing and no global state.
