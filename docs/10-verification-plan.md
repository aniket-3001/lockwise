# 10 · Verification plan

The product's value is trustworthy statements about database behaviour, so verification is a product feature. Expected values never come from the code under test (RULE-17); they come from real servers.

## 1. Layers of evidence

| Layer | What it establishes | Tooling |
|---|---|---|
| L0 Harness known answers | The probe harness itself is correct: cases with outcomes certain by construction (known rewrite, known no-rewrite, known lock) and two independent signals per observation agree | Known-answer suite; cross-signal checks |
| L1 Parser and splitter | Every statement is recognised and split correctly | Corpus of real migrations and PostgreSQL's own regression SQL; fuzzing |
| L2 Catalogue reproduction | Recorded behaviour still reproduces on real servers | `verify-catalogue` on every supported version |
| L3 Prediction vs server | The *pipeline* (classifier, factor extraction, schema context, lookup) predicts what a fresh observation shows, on schemas generated independently of the probe templates, including random variation of factors declared irrelevant | Differential harness against containers; hypothesis-generated schemas |
| L4 Lock conflict table | "What blocks what" matches the server | Pairwise probing of all lock modes |
| L5 Plan verification | Every plan reaches the same schema and data and respects budgets | Execution on scratch servers |
| L6 Estimator accuracy | Estimates fall within the stated error band | Calibration corpus with measured runs |
| L7 Simulation fidelity | Simulated stalls match predicted blocking; clean-up always happens | Scenario tests |
| L8 Safety interlocks | Nothing writes to a non-disposable target; collectors are read-only | Negative tests |
| L9 Property tests | Invariants hold over generated schemas and statements | `hypothesis` |
| L10 Mutation testing | Tests detect wrong rules | `mutmut` |
| L11 Documentation claims | Every documented behaviour has a test or evidence entry | Claims registry |
| L12 Cross-platform parity | Same output on Linux, macOS, Windows for offline analysis | CI matrix |

## 2. Test servers
A fixture manages containers for every supported major version, pinned by tag and digest. A test that needs a server is skipped only when no container runtime exists, and the summary names the skipped layers; a run with skipped server tests is never reported as fully green.

## 3. Test families

### 3.0 Harness validation (L0)
Before any catalogue record is trusted, the harness runs its known-answer suite and must reproduce each answer; it also runs each observation through two independent signals (for example file identifier and WAL volume for rewrite; lock view and a competing session for blocking). A disagreement marks the record `contested`. A deliberately broken harness (a mutated rewrite detector) must make the suite fail.

### 3.1 Prediction against the server (L3)
L3 tests the pipeline, not the harness (that is L0) and not the catalogue against itself (that is L2 drift). A generator, independent of the probe templates, builds schemas by varying table properties (column types, defaults, indexes, constraints, partitioning, inheritance, triggers, dependent objects) *including factors the templates declared irrelevant*. Any dependence on a declared-irrelevant factor invalidates that declaration. Cases outside the coverage manifest must be predicted `UNKNOWN`. For every case, on every version:
1. Run the statement on a fresh table in a transaction.
2. Read the locks held on the table, its indexes, its toast relation and related tables from the server before commit.
3. Detect rewrite by comparing physical file identifiers before and after.
4. Detect scan under lock by timing across sizes and the server's progress views.
5. Compare with Lockwise's prediction (made without seeing the observation).
The suite fails on any mismatch. Mismatches that reveal version differences are added to the catalogue and to the documented behaviour. Verdict computation (05 §4) is tested separately with hand-built tables of (lock mode, hold class, context) → verdict, and with the properties in §3.11.

### 3.2 Lock conflict table (L4)
For each pair of lock modes, two sessions attempt to hold both on one table; the test records whether the second blocks. The result must equal the table the analysis uses.

### 3.3 Type-change matrix (L3)
Every ordered pair of built-in types with a cast, with and without `USING`, with and without an index and a constraint on the column, on every version: observed outcome (no change, metadata only, scan, rewrite) equals the matrix.

### 3.4 Rule tests
Each rule has: a positive test (a migration that must trigger it, run on a real server to confirm the harm is real), a negative test (a safe variant that must not trigger it, run on a real server to confirm it is safe), and a version-boundary test where behaviour changed. For `SAFE` verdicts, the test demonstrates no blocking under a concurrent workload.

### 3.5 Plan verification (L5)
For every pattern, on every version and several table sizes:
- final schema equality with the original migration, via catalog comparison;
- data preservation by checksums over affected columns and row counts;
- per-step observed lock hold within the declared budget;
- concurrent writes: a workload modifies rows during the plan and its backfill; no write is lost;
- idempotence: re-running the plan is safe;
- rollback: each step's rollback restores the previous state;
- failure injection: interrupt between steps and resume, with a lock timeout forced by a competing session, with a unique violation during an index build.

### 3.6 Estimator accuracy (L6)
A calibration corpus of measured runs across sizes and statement shapes defines the error band for each estimate type. A test fails if the median relative error or the proportion inside the stated band regresses.

### 3.7 Simulation (L7)
Scenario tests with known outcomes: a rewrite on a busy table must produce a stall of at least the predicted order of magnitude; a verified safe plan must keep p99 latency inside the budget; containers and volumes must be gone after success, failure and interrupt (a test sends interrupts at random points).

### 3.8 Safety (L8)
- A write-attempting code path invoked with a non-disposable target is refused.
- The interlock refuses a replica, a database lacking the scratch marker, and a missing confirmation.
- The collector is run against a server with an observer that records every statement; none may write; a deliberately injected write is blocked by the read-only transaction.
- A scan for credential strings across all outputs of a test run finds none.

### 3.9 Parser and splitter (L1)
A corpus of migrations from open-source projects covering many styles, plus the server's regression SQL. Fuzzing with random statement fragments checks that nothing crashes. Splitter tests cover dollar quotes, nested comments, `COPY` blocks, meta-commands and unusual quoting.

### 3.10 Interface tests
Command-line tests for each command, exit codes and formats; JSON validated against its schema; SARIF validated against its schema; the HTML report opened in a headless browser to verify no external requests and keyboard operation; the GitHub Action exercised on a sample repository.

### 3.11 Property tests (L9)
Examples: severity changes never change a verdict; an `UNSAFE` or `RISKY` statement always has a finding at `DANGER` or above under default policy; estimates never lower a verdict; adding irrelevant whitespace or comments never changes the verdict; reordering independent statements does not change per-statement findings; a statement judged `SAFE` is never judged `UNSAFE` by a rule on the same evidence; verdict is monotone in policy strictness; schema-context removal never turns `UNKNOWN` into `SAFE`.

## 4. Mutation testing and coverage
Mutation testing (Linux CI only) runs over the rules, verdict logic, estimator, planner and splitter. Target at least **85 %** of mutants killed in rules and planner, **80 %** elsewhere. Coverage floor 90 % lines and 80 % branches in the same modules. Surviving mutants are justified or covered by new tests.

## 5. Claims registry
`docs/claims.toml` lists each behavioural claim in the README and guides with the test or evidence record that supports it; the build fails if a claim lacks one, the record is missing, or a number in the text differs from what the test asserts.

## 6. Commands
| Command | What it runs | Expected duration |
|---|---|---|
| `make test` | L1, L9 (reduced), verdict-table tests, offline rule tests with recorded server evidence, interface tests, lint and types | under 3 minutes |
| `make test-harness` | L0 known-answer suite (needs a container) | under 5 minutes |
| `make test-server` | L3, L4, L5 for the latest version | under 20 minutes |
| `make test-all-versions` | L2–L5 for every supported version | long; before releases |
| `make verify-catalogue` | Drift check on a sample of entries | under 10 minutes |
| `make mutate` | Mutation testing | long |
| `make claims` | Claims registry check | seconds |

`make test` works on a clean checkout with only the language runtime installed; recorded server evidence is used so no container is needed for it, and the summary says which layers were skipped.

## 7. Release gate
A release requires: the related-work comparison in 01 §8 rechecked against current tools, L0 green, all server layers green on every supported version, mutation and coverage thresholds met, claims check green, estimator accuracy within bands, safety tests green, cross-platform parity, and a fresh-checkout run of the demo environment following only the README.
