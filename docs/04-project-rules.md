# 04 · Project rules

Invariants of the project. A change that breaks a rule is a defect regardless of what else it improves.

## Truthfulness

**RULE-01 · Four-valued verdicts with a strict meaning.** Every statement and migration is `SAFE`, `RISKY`, `UNSAFE` or `UNKNOWN`, computed by the algorithm in [05 §4](05-architecture.md). `SAFE` means positive observed evidence that, for the exact statement shape and factor vector, in the exact schema context, on the target version, no traffic-blocking lock has a size-dependent or failing hold and lock waiting is bounded. Absence of a known problem is `UNKNOWN`, never `SAFE`. Verdicts come from physical facts; severities and estimates never lower a verdict.

**RULE-02 · Evidence for every finding.** Every finding cites evidence. Any claim about locks, rewrites, scans, WAL, duration, blocking or failure cites an **observed** catalogue entry (what the server did, on which version, with which settings, and how to reproduce it). A finding that rests only on a property of the statement or context (for example a missing `IF NOT EXISTS`) cites **structural** evidence: the rule's documented basis and its test. Structural evidence can never support a physical claim. A finding without evidence is not emitted.

**RULE-03 · Observed beats documented.** Where server documentation and observed behaviour disagree, the observed behaviour wins and the disagreement is recorded in the catalogue.

**RULE-04 · Estimates are labelled.** Predicted durations, volumes and queue lengths are always shown as estimates with their assumptions and error band. Measured values come only from simulation or collection and are labelled as measured.

**RULE-05 · Unknown stays unknown.** Missing schema context, unresolved variables, dynamic SQL and unsupported statements produce `UNKNOWN`. No later stage, option or output format upgrades `UNKNOWN` to `SAFE`.

**RULE-06 · No unverified plan is presented as safe.** A generated plan is shown as verified only after it has run on a scratch server and passed every check. Otherwise it is labelled unverified, with the reason.

## Safety

**RULE-07 · Never write to a database you were not told is disposable.** Writes happen on containers the tool created, or on a user-provided scratch database that has passed every interlock. Production-looking targets are refused.

**RULE-08 · Read-only really means read-only.** Collectors use read-only transactions, short timeouts and a statement allow-list. They are tested to be unable to change state.

**RULE-09 · Secrets stay secret.** Credentials never appear in logs, reports, catalogue records or error messages.

**RULE-10 · Offline by default.** Analysis uses the shipped catalogue and local files. Network or database access happens only when the user supplies a connection or asks for a probe or simulation.

**RULE-11 · Clean up always.** Containers, networks, volumes and temporary files created by the tool are removed on success, failure and interruption.

## Behaviour

**RULE-12 · Fail loudly.** Invalid input, unsupported statements, missing prerequisites and exceeded limits produce a specific error or `UNKNOWN` with a reason, never silence.

**RULE-13 · Deterministic output.** The same inputs, catalogue, configuration and seed give the same output on every platform and run.

**RULE-14 · Suppression needs a reason.** Every ignore directive and configuration exception names the rule and carries a written reason; otherwise loading fails.

**RULE-15 · Respect the server's own parser and quoting.** SQL is parsed with PostgreSQL's parser; generated SQL quotes identifiers and literals with the server's rules.

**RULE-16 · Version specificity.** Rules and evidence are keyed by server major version. A statement is never judged using another version's evidence.

## Quality

**RULE-17 · Expected values come from the server, through a validated harness.** Test expectations derive from observations of real servers made by a harness that has passed its known-answer suite (RULE-26), from the server's documented lock conflict table checked against observation, or from hand-verified examples. They are never produced by running the code under test and recording the output. Recorded output is used only to guard message formatting. A test that compares the catalogue with a re-run of the same probe is a drift check, not evidence of correctness.

**RULE-18 · Every claim has a test.** A behavioural statement in documentation is linked to a test or catalogue entry.

**RULE-19 · Every defect becomes a test.** A bug is reproduced by a test before being fixed, and the test stays.

**RULE-20 · Rules are small and independent.** Each rule is a self-contained unit with a trigger, an evidence reference, a severity, a remedy and tests.

**RULE-21 · One source of truth.** The rule reference, the support matrix and the command reference are generated from the program's data.

**RULE-22 · Stable contracts.** Exit codes, rule identifiers, option names, report schemas and the catalogue format change only with a version change and a documented migration.

**RULE-23 · Reproducible catalogue.** The catalogue is produced by scripts in the repository, content-hashed, with provenance; a drift check detects entries that no longer reproduce.

## Knowledge integrity

**RULE-24 · Exact match, no extrapolation.** A catalogue lookup matches version, shape and the full factor vector exactly. A combination that was not probed is `UNKNOWN`. Only sizes are interpolated, and only for durations.

**RULE-25 · Missing context never lowers a verdict.** For unresolved context the tool considers every possible value; if outcomes differ, the verdict is `UNKNOWN` and the worst case is stated.

**RULE-26 · The harness is itself tested.** The probe harness passes a known-answer suite, and each observation is backed by two independent signals; disagreement makes a record `contested` and unusable as evidence.

## Security

**RULE-27 · Migration SQL is untrusted.** Static analysis never executes it. Execution happens only in network-isolated, resource-capped containers.

**RULE-28 · Credentials never on the command line.** Passwords and connection strings with secrets are accepted only from the environment, service files or a password file.
